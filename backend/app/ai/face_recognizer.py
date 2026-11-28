"""
AI Interface Module — Face Recognition Stub
============================================
This file defines the contract between the Backend (you) and the AI module (Nithya).

HOW IT WORKS:
  - The backend calls `FaceRecognizer.extract_embedding(image_bytes)`.
  - Nithya replaces the stub logic inside with his real AI model.
  - The backend NEVER needs to know HOW the AI works — just what it returns.

NITHYA: Replace the body of `extract_embedding()` with your real model code.
        The return type must stay the same: list[float] (512 numbers) or None.
"""

from __future__ import annotations

import numpy as np


class FaceQualityResult:
    """Result of a face quality check on a single image."""

    def __init__(
        self,
        has_face: bool,
        quality_score: float,
        embedding: list[float] | None,
        error: str | None = None,
    ) -> None:
        self.has_face = has_face           # Was a face detected at all?
        self.quality_score = quality_score  # 0.0 (bad) → 1.0 (perfect)
        self.embedding = embedding          # 512-float vector, or None
        self.error = error                  # Optional error message


class FaceRecognizer:
    """
    Thin adapter around Nithya's AI model.

    The backend loads this ONCE at startup (see lifespan in main.py).
    All scan requests share the same instance so the model is not
    reloaded on every request.

    NITHYA: implement _load_model() and extract_embedding().
    """

    _instance: "FaceRecognizer | None" = None  # Singleton holder

    def __init__(self) -> None:
        self._model = self._load_model()

    @classmethod
    def get_instance(cls) -> "FaceRecognizer":
        """Return (or create) the shared singleton instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ------------------------------------------------------------------
    # NITHYA: replace everything inside _load_model() and extract_embedding()
    # ------------------------------------------------------------------

    def _load_model(self):
        """Load and return the AI model. Called ONCE at startup."""
        # STUB — replace with real model loading, e.g.:
        # from deepface import DeepFace
        # return DeepFace  # or your custom model object
        print("[AI] Face recognition model loaded (STUB — replace with real model)")
        return None

    def extract_embedding(self, image_bytes: bytes) -> FaceQualityResult:
        """
        Given raw image bytes, detect a face and return its embedding.

        Parameters
        ----------
        image_bytes : bytes
            Raw bytes of the uploaded image (JPEG, PNG, etc.)

        Returns
        -------
        FaceQualityResult
            .has_face      → False if no face detected
            .quality_score → float 0.0–1.0
            .embedding     → list of 512 floats, or None if no face / low quality
            .error         → optional string describing any failure
        """
        # ----------------------------------------------------------------
        # STUB IMPLEMENTATION — produces a random 512-float vector.
        # Nithya: replace this block with real inference code.
        # ----------------------------------------------------------------
        rng = np.random.default_rng()
        fake_vec = rng.random(512).tolist()
        return FaceQualityResult(
            has_face=True,
            quality_score=0.95,
            embedding=fake_vec,
        )
        # ----------------------------------------------------------------
