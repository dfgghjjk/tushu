from __future__ import annotations

import argparse
import json
import math
import tarfile
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


LFW_URLS = [
    "https://vis-www.cs.umass.edu/lfw/lfw-deepfunneled.tgz",
    "http://vis-www.cs.umass.edu/lfw/lfw-deepfunneled.tgz",
]


@dataclass
class Sample:
    path: Path
    label: int
    name: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train a lightweight identity classifier on LFW embeddings extracted by OpenCV YuNet/SFace."
    )
    parser.add_argument("--data-dir", type=Path, default=Path("data/lfw"))
    parser.add_argument("--output-dir", type=Path, default=Path("tmp/lfw_sface_training"))
    parser.add_argument("--detector", type=Path, default=Path("ai-service/models/face_detection_yunet_2023mar.onnx"))
    parser.add_argument("--recognizer", type=Path, default=Path("ai-service/models/face_recognition_sface_2021dec.onnx"))
    parser.add_argument("--min-images", type=int, default=8, help="Minimum images required for each selected identity.")
    parser.add_argument("--max-people", type=int, default=30, help="Limit identities for a quick local experiment.")
    parser.add_argument("--max-images-per-person", type=int, default=20)
    parser.add_argument("--epochs", type=int, default=800)
    parser.add_argument("--learning-rate", type=float, default=0.4)
    parser.add_argument("--train-ratio", type=float, default=0.7)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--force-download", action="store_true")
    return parser.parse_args()


def download_file(urls: list[str], target: Path, force: bool = False) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.stat().st_size > 0 and not force:
        print(f"Using existing archive: {target}")
        return

    last_error: Exception | None = None
    for url in urls:
        print(f"Downloading LFW archive from {url}")
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=180) as response, target.open("wb") as output:
                total = int(response.headers.get("Content-Length", "0") or "0")
                received = 0
                started = time.time()
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    output.write(chunk)
                    received += len(chunk)
                    if total:
                        pct = received * 100 / total
                        elapsed = max(time.time() - started, 1e-6)
                        speed = received / elapsed / 1024 / 1024
                        print(f"\r  {pct:5.1f}%  {speed:5.1f} MB/s", end="")
                print()
            return
        except Exception as exc:  # pragma: no cover - network dependent
            last_error = exc
            print(f"Download failed: {exc}")
            if target.exists():
                target.unlink()

    raise RuntimeError(f"Could not download LFW archive. Last error: {last_error}")


def is_safe_tar_member(base_dir: Path, member_name: str) -> bool:
    destination = (base_dir / member_name).resolve()
    return str(destination).startswith(str(base_dir.resolve()))


def extract_archive(archive: Path, data_dir: Path) -> Path:
    extracted = data_dir / "lfw-deepfunneled"
    if extracted.exists():
        print(f"Using existing extracted dataset: {extracted}")
        return extracted

    print(f"Extracting {archive}")
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar.getmembers():
            if not is_safe_tar_member(data_dir, member.name):
                raise RuntimeError(f"Unsafe archive member blocked: {member.name}")
        tar.extractall(data_dir)
    return extracted


def collect_samples(
    dataset_dir: Path,
    min_images: int,
    max_people: int,
    max_images_per_person: int,
    rng: np.random.Generator,
) -> tuple[list[Sample], list[str]]:
    people = []
    for person_dir in sorted(path for path in dataset_dir.iterdir() if path.is_dir()):
        images = sorted(person_dir.glob("*.jpg"))
        if len(images) >= min_images:
            people.append((person_dir.name, images))

    people.sort(key=lambda item: (-len(item[1]), item[0]))
    people = people[:max_people]
    if not people:
        raise RuntimeError(f"No identities with at least {min_images} images were found in {dataset_dir}")

    samples: list[Sample] = []
    names: list[str] = []
    for label, (name, images) in enumerate(people):
        names.append(name)
        selected = images[:max_images_per_person]
        rng.shuffle(selected)
        for image_path in selected:
            samples.append(Sample(path=image_path, label=label, name=name))

    rng.shuffle(samples)
    print(f"Selected {len(names)} identities and {len(samples)} images.")
    return samples, names


def create_engines(detector_path: Path, recognizer_path: Path):
    if not detector_path.exists():
        raise FileNotFoundError(f"Detector model not found: {detector_path}")
    if not recognizer_path.exists():
        raise FileNotFoundError(f"Recognizer model not found: {recognizer_path}")

    detector = cv2.FaceDetectorYN_create(
        str(detector_path),
        "",
        (320, 320),
        score_threshold=0.75,
        nms_threshold=0.3,
        top_k=5000,
    )
    recognizer = cv2.FaceRecognizerSF_create(str(recognizer_path), "")
    return detector, recognizer


def extract_embedding(image_path: Path, detector, recognizer) -> np.ndarray | None:
    image = cv2.imread(str(image_path))
    if image is None:
        return None

    height, width = image.shape[:2]
    detector.setInputSize((width, height))
    _, faces = detector.detect(image)

    if faces is not None and len(faces) > 0:
        face = sorted(faces, key=lambda row: float(row[2] * row[3] * row[14]), reverse=True)[0]
        aligned = recognizer.alignCrop(image, face)
    else:
        # LFW is already face-cropped. This fallback keeps the experiment running
        # when the detector misses a low-quality cropped face.
        aligned = cv2.resize(image, (112, 112), interpolation=cv2.INTER_AREA)

    feature = recognizer.feature(aligned).flatten().astype(np.float32)
    norm = float(np.linalg.norm(feature))
    if norm <= 1e-12 or not np.isfinite(norm):
        return None
    return feature / norm


def build_feature_matrix(samples: list[Sample], detector, recognizer) -> tuple[np.ndarray, np.ndarray, list[Sample], int]:
    features: list[np.ndarray] = []
    labels: list[int] = []
    valid_samples: list[Sample] = []
    failed = 0

    for idx, sample in enumerate(samples, start=1):
        feature = extract_embedding(sample.path, detector, recognizer)
        if feature is None:
            failed += 1
        else:
            features.append(feature)
            labels.append(sample.label)
            valid_samples.append(sample)
        if idx % 50 == 0 or idx == len(samples):
            print(f"Extracted embeddings: {idx}/{len(samples)}")

    if not features:
        raise RuntimeError("No valid face embeddings were extracted.")

    return np.vstack(features), np.array(labels, dtype=np.int64), valid_samples, failed


def stratified_split(labels: np.ndarray, train_ratio: float, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    train_indices: list[int] = []
    test_indices: list[int] = []
    for label in sorted(np.unique(labels)):
        indices = np.flatnonzero(labels == label)
        rng.shuffle(indices)
        split_at = max(1, int(math.floor(len(indices) * train_ratio)))
        split_at = min(split_at, len(indices) - 1) if len(indices) > 1 else len(indices)
        train_indices.extend(indices[:split_at].tolist())
        test_indices.extend(indices[split_at:].tolist())

    rng.shuffle(train_indices)
    rng.shuffle(test_indices)
    return np.array(train_indices, dtype=np.int64), np.array(test_indices, dtype=np.int64)


def one_hot(labels: np.ndarray, class_count: int) -> np.ndarray:
    encoded = np.zeros((len(labels), class_count), dtype=np.float32)
    encoded[np.arange(len(labels)), labels] = 1.0
    return encoded


def softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - logits.max(axis=1, keepdims=True)
    exp = np.exp(shifted)
    return exp / exp.sum(axis=1, keepdims=True)


def train_softmax(
    x_train: np.ndarray,
    y_train: np.ndarray,
    class_count: int,
    epochs: int,
    learning_rate: float,
    seed: int,
) -> tuple[np.ndarray, np.ndarray, list[float]]:
    rng = np.random.default_rng(seed)
    weights = rng.normal(0.0, 0.01, size=(x_train.shape[1], class_count)).astype(np.float32)
    bias = np.zeros(class_count, dtype=np.float32)
    targets = one_hot(y_train, class_count)
    losses: list[float] = []

    for epoch in range(1, epochs + 1):
        logits = x_train @ weights + bias
        probabilities = softmax(logits)
        loss = -np.log(probabilities[np.arange(len(y_train)), y_train] + 1e-12).mean()
        losses.append(float(loss))

        gradient = (probabilities - targets) / len(y_train)
        weights -= learning_rate * (x_train.T @ gradient)
        bias -= learning_rate * gradient.sum(axis=0)

        if epoch == 1 or epoch % 100 == 0 or epoch == epochs:
            print(f"epoch={epoch:04d} loss={loss:.4f}")

    return weights, bias, losses


def accuracy(x: np.ndarray, y: np.ndarray, weights: np.ndarray, bias: np.ndarray) -> float:
    predictions = np.argmax(x @ weights + bias, axis=1)
    return float((predictions == y).mean())


def centroid_accuracy(x_train: np.ndarray, y_train: np.ndarray, x_test: np.ndarray, y_test: np.ndarray, class_count: int) -> float:
    centroids = []
    for label in range(class_count):
        center = x_train[y_train == label].mean(axis=0)
        center /= np.linalg.norm(center) + 1e-12
        centroids.append(center)
    centroid_matrix = np.vstack(centroids)
    predictions = np.argmax(x_test @ centroid_matrix.T, axis=1)
    return float((predictions == y_test).mean())


def main() -> None:
    args = parse_args()
    args.data_dir.mkdir(parents=True, exist_ok=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(args.seed)
    archive = args.data_dir / "lfw-deepfunneled.tgz"
    download_file(LFW_URLS, archive, force=args.force_download)
    dataset_dir = extract_archive(archive, args.data_dir)

    samples, names = collect_samples(
        dataset_dir,
        min_images=args.min_images,
        max_people=args.max_people,
        max_images_per_person=args.max_images_per_person,
        rng=rng,
    )
    detector, recognizer = create_engines(args.detector, args.recognizer)
    features, labels, valid_samples, failed = build_feature_matrix(samples, detector, recognizer)

    train_idx, test_idx = stratified_split(labels, args.train_ratio, rng)
    x_train, y_train = features[train_idx], labels[train_idx]
    x_test, y_test = features[test_idx], labels[test_idx]
    if len(x_test) == 0:
        raise RuntimeError("No test samples were produced. Increase max-images-per-person or lower min-images.")

    weights, bias, losses = train_softmax(
        x_train,
        y_train,
        class_count=len(names),
        epochs=args.epochs,
        learning_rate=args.learning_rate,
        seed=args.seed,
    )

    train_acc = accuracy(x_train, y_train, weights, bias)
    test_acc = accuracy(x_test, y_test, weights, bias)
    nearest_centroid_acc = centroid_accuracy(x_train, y_train, x_test, y_test, len(names))

    model_path = args.output_dir / "lfw_sface_softmax_classifier.npz"
    np.savez(
        model_path,
        weights=weights,
        bias=bias,
        labels=np.array(names),
        detector=str(args.detector),
        recognizer=str(args.recognizer),
    )

    metrics = {
        "dataset": "LFW deepfunneled",
        "dataset_url": LFW_URLS[0],
        "selected_identities": len(names),
        "selected_images": len(samples),
        "valid_embeddings": int(len(features)),
        "failed_embeddings": int(failed),
        "train_samples": int(len(x_train)),
        "test_samples": int(len(x_test)),
        "epochs": int(args.epochs),
        "learning_rate": float(args.learning_rate),
        "train_accuracy": train_acc,
        "test_accuracy": test_acc,
        "nearest_centroid_test_accuracy": nearest_centroid_acc,
        "model_path": str(model_path),
        "class_names": names,
        "final_loss": losses[-1],
    }
    metrics_path = args.output_dir / "metrics.json"
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nTraining complete")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
