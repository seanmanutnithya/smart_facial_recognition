import os
import numpy as np
from src.core.face_engine import get_embedding

DATASET = "dataset"
THRESHOLD = 0.5
IMG_EXT = (".jpg", ".jpeg", ".png")

def load_dataset():
    """Returns {person: [(filename, embedding), ...]} and a list of skipped files."""
    data, skipped = {}, []
    for person in sorted(os.listdir(DATASET)):
        folder = os.path.join(DATASET, person)
        if not os.path.isdir(folder):
            continue
        for fname in sorted(os.listdir(folder)):
            if not fname.lower().endswith(IMG_EXT):
                continue
            with open(os.path.join(folder, fname), "rb") as f:
                emb, err = get_embedding(f.read())
            if err:
                skipped.append((person, fname, err))
            else:
                data.setdefault(person, []).append((fname, emb))
    return data, skipped

def main():
    data, skipped = load_dataset()

    print("=== Embedding results ===")
    for person, items in data.items():
        print(f"{person}: {len(items)} usable images")
    for person, fname, err in skipped:
        print(f"  SKIPPED {person}/{fname}: {err}")

    # Split: first 2 images of each person = enrolled, the rest = test
    enrolled, tests = [], []
    for person, items in data.items():
        for i, (fname, emb) in enumerate(items):
            (enrolled if i < 2 else tests).append((person, fname, emb))

    if not enrolled or not tests:
        print("\nNeed at least 3 usable images per person for the match test.")
        return

    matrix = np.stack([e[2] for e in enrolled])          # (N, 512)
    owners = [e[0] for e in enrolled]

    print("\n=== Recognition test ===")
    correct = wrong = rejected = 0
    same_scores, diff_scores = [], []

    for person, fname, emb in tests:
        scores = matrix @ emb                              # cosine similarity
        best = int(np.argmax(scores))
        best_score = float(scores[best])
        predicted = owners[best] if best_score >= THRESHOLD else None

        for o, s in zip(owners, scores):
            (same_scores if o == person else diff_scores).append(float(s))

        if predicted == person:
            correct += 1; tag = "OK   "
        elif predicted is None:
            rejected += 1; tag = "MISS "
        else:
            wrong += 1; tag = "WRONG"
        print(f"{tag} {person}/{fname} -> {predicted} (score {best_score:.3f})")

        total = len(tests)
    print(f"\nCorrect: {correct}/{total}  Wrong person: {wrong}  Rejected: {rejected}")

    if same_scores:
        print(f"Same-person scores: mean {np.mean(same_scores):.3f}, min {np.min(same_scores):.3f}")
    else:
        print("No same-person scores available.")

    if diff_scores:
        print(f"Different-person scores: mean {np.mean(diff_scores):.3f}, max {np.max(diff_scores):.3f}")
        print("A good threshold lies between the 'different max' and the 'same min'.")
    else:
        print("Only one person in the dataset, so there are no different-person scores.")
        print("Add at least one more person folder to tune the threshold.")

if __name__ == "__main__":
    main()