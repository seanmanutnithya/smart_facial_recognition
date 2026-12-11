"""
AI Interface Module — Face Recognition Stub
===========================================
This file defines the contract between the Backend and the AI module (Nithya).

HOW IT WORKS:
  - The backend calls `FaceRecognizer.extract_embedding(image_bytes)`.
  - Nithya replaces the stub logic inside with his real AI model.
  - The backend NEVER needs to know HOW the AI works — just what it returns.

NITHYA: Replace the body of `extract_embedding()` with your real model code.
        The return type must stay the same: list[float] (512 numbers) or None.
"""

from __future__ import annotations

import os
import httpx
from fastapi import HTTPException
from components.src.config.config import settings


class FaceQualityResult:
    """Result of a face quality check on a single image."""

    def __init__(
        self,
        has_face: bool,
        quality_score: float,
        embedding: list[float] | None,
        error: str | None = None,
    ) -> None:
        self.has_face = has_face            # Was a face detected at all?
        self.quality_score = quality_score  # 0.0 (bad) -> 1.0 (perfect)
        self.embedding = embedding          # 512-float vector, or None
        self.error = error                  # Optional error message


class FaceRecognizer:
    """
    Thin adapter around Nithya's AI model.

    The backend loads this ONCE at startup (see lifespan in index.py).
    All scan requests share the same instance so the model is not
    reloaded on every request.

    NITHYA: implement _load_model() and extract_embedding().
    """

    _instance: "FaceRecognizer | None" = None  # Singleton holder

    def __init__(self) -> None:
        self._client: httpx.Client = self._load_model()

    @classmethod
    def get_instance(cls) -> "FaceRecognizer":
        """Return (or create) the shared singleton instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load_model(self) -> httpx.Client:
        """Load and return the AI model. Called ONCE at startup."""
        print("[AI] Face recognition model loaded (STUB — replace with real model)")
        return httpx.Client(base_url = settings.ai_url,timeout=30.0)

    def extract_embedding(self, image_bytes: bytes) -> FaceQualityResult:
        """
        Given raw image bytes, detect a face and return its embedding.
        """

        try : 
            response = self._client.post(
                "/embed",
                files={"image": ("frame.jpg", image_bytes, "image/jpeg")},
            )
            response.raise_for_status()
        except httpx.RequestError as exc :
            raise HTTPException(
                status_code=502,
                detail=f"AI service return error {exc.response.status_code}",
            ) from exc
        data = response.json()
        return FaceQualityResult(
            has_face=data["has_face"],
            quality_score=data["quality_score"],
            embedding=data["embedding"],
            error=data.get("error")
        )
      
