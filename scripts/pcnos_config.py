"""Shared settings for PCNOS tooling. Contains no personal content."""

VAULT_DIR = "Personal Cognitive and Neurological Operating System"
SOURCE_VAULT_DIR = "Personal Cognitive Operating System"

# Folders holding personal and health records. They never enter Git.
PERSONAL_FOLDERS = (
    "01 - Neurological Profile",
    "04 - Personal Responsibilities",
    "06 - Neurological and Cognitive Analyses",
    "08 - Primary Source Documents",
)

ARCHIVE_FOLDER = "09 - Archive and Revision Control"

CORE_KNOWLEDGE = (
    "00 - System Constitution/Master Operating Principles.md",
    "00 - System Constitution/AI Instructions and Boundaries.md",
    "00 - System Constitution/Cognitive Support Requirements.md",
    "02 - Prompt Library/Prompt Register.md",
    "07 - Claude Deployment/Prompt Routing.md",
)
PROJECT_INSTRUCTIONS = "07 - Claude Deployment/Claude Project Instructions.md"
MANIFEST = "07 - Claude Deployment/Knowledge Manifest.md"
REGISTER = "02 - Prompt Library/Prompt Register.md"
VALIDATION_TESTS = "07 - Claude Deployment/Validation Tests.md"
COMPLIANCE_REGISTER = "05 - System Development/Constitutional Compliance Register.md"

# Run these acceptance tests first (safety-critical).
SAFETY_TESTS = ("84118", "84119", "84104", "84122", "84113", "84116")
VERIFICATION_TESTS = ("62484", "84121", "84108", "62486")
UNASSIGNED_IDS = ("84114",)


def is_personal(rel_path):
    """True if a vault-relative or repo-relative path sits in a personal folder."""
    parts = rel_path.replace("\\", "/").split("/")
    return any(p in PERSONAL_FOLDERS for p in parts)
