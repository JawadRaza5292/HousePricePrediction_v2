from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    """
    Central configuration for the Real Estate Data Collection Pipeline.
    """

    # ==========================
    # Application Settings
    # ==========================
    DATABASE_NAME: str = "properties.db"
    LOG_LEVEL: str = "INFO"
    DEFAULT_CITY: str = "Nawabshah"

    # ==========================
    # Supported Cities
    # ==========================
    SUPPORTED_CITIES: tuple[str, ...] = (
        "Nawabshah",
        "Karachi",
        "Hyderabad",
        "Sukkur",
        "Larkana",
        "Mirpurkhas",
        "Khairpur",
        "Jacobabad",
    )

    # ==========================
    # Supported Property Types
    # ==========================
    SUPPORTED_PROPERTY_TYPES: tuple[str, ...] = (
        "House",
        "Flat",
        "Upper Portion",
        "Lower Portion",
        "Farm House",
        "Penthouse",
    )

    def __post_init__(self) -> None:
        """
        Initialize all project paths.
        """
        object.__setattr__(self, "project_root", self._detect_project_root())

        object.__setattr__(self, "collector_dir", self.project_root / "collector")

        object.__setattr__(self, "database_dir", self.project_root / "database")
        object.__setattr__(
            self,
            "database_path",
            self.database_dir / self.DATABASE_NAME,
        )

        object.__setattr__(self, "dataset_dir", self.project_root / "dataset")
        object.__setattr__(
            self,
            "raw_data_dir",
            self.dataset_dir / "raw_data",
        )
        object.__setattr__(
            self,
            "cleaned_data_dir",
            self.dataset_dir / "cleaned_data",
        )
        object.__setattr__(
            self,
            "final_data_dir",
            self.dataset_dir / "final_data",
        )

        object.__setattr__(self, "logs_dir", self.project_root / "logs")
        object.__setattr__(
            self,
            "log_file",
            self.logs_dir / "application.log",
        )

    def _detect_project_root(self) -> Path:
        """
        Detect the project root directory.
        """
        return Path(__file__).resolve().parent.parent

    def create_directories(self) -> None:
        """
        Create all required project directories.
        """
        directories = [
            self.database_dir,
            self.raw_data_dir,
            self.cleaned_data_dir,
            self.final_data_dir,
            self.logs_dir,
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)


# ==========================================
# Global Configuration Object
# ==========================================

CONFIG = Config()

# Skip directory creation on Vercel (read-only filesystem at /var/task).
# VERCEL environment variable is set automatically by the Vercel runtime.
# On local Windows development this block runs normally.
import os as _os
if not _os.environ.get("VERCEL"):
    CONFIG.create_directories()


# ==========================================
# Test Configuration
# ==========================================

if __name__ == "__main__":
    print("=" * 60)
    print("House Price Prediction v2")
    print("Configuration Module")
    print("=" * 60)

    print("\nProject Root:")
    print(CONFIG.project_root.resolve())

    print("\nDatabase:")
    print(CONFIG.database_path.resolve())

    print("\nRaw Data:")
    print(CONFIG.raw_data_dir.resolve())

    print("\nCleaned Data:")
    print(CONFIG.cleaned_data_dir.resolve())

    print("\nFinal Data:")
    print(CONFIG.final_data_dir.resolve())

    print("\nLogs:")
    print(CONFIG.logs_dir.resolve())

    print("\nConfiguration Loaded Successfully!")