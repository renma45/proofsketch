"""proofsketch — informal claim → structured proof outline."""

from proofsketch.client import ClientConfig, ProofsketchClient
from proofsketch.core import sketch
from proofsketch.proof import ProofOutline, ProofStep

__all__ = ["ClientConfig", "ProofOutline", "ProofStep", "ProofsketchClient", "sketch"]
__version__ = "0.1.0"
