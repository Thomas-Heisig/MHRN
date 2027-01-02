# ============================================================================
# MHRN — Dockerfile
# ============================================================================
# Multi-stage build for minimal production image.
#
# Build:    docker build -t mhrn .
# Run:      docker run --rm -p 8767:8767 mhrn
# Run with: docker run --rm -v ./configs:/app/configs mhrn \
#             python -m src.main --config configs/poc_config.yaml
# ============================================================================

# ---- Build stage -----------------------------------------------------------
FROM python:3.13.18-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f AS builder

WORKDIR /build

# Build the exact authentic Linux backport in the SAME pinned runtime base.
# Unsupported architecture/ABI fails closed instead of restoring stock Pillow.
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev binutils patch \
    && rm -rf /var/lib/apt/lists/*
COPY scripts/security/pillow_backport/ /build/scripts/security/pillow_backport/
RUN python -I scripts/security/pillow_backport/calibrate.py build --output /build/pillow-backport

# Install build dependencies
RUN pip install --no-cache-dir build "setuptools>=68" wheel

# Copy package metadata and sources
COPY pyproject.toml setup.py README.md LICENSE ./
COPY src/ src/

# Build wheel
RUN python -m build --wheel --no-isolation

# ---- Runtime stage ---------------------------------------------------------
FROM python:3.13.18-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f

WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Carry native-built artifact + receipt from authenticated same Docker build.
# Runtime does not ship a compiler or vulnerable original wheel.
COPY scripts/security/pillow_backport/ /app/scripts/security/pillow_backport/
COPY --from=builder /build/pillow-backport/*.whl /opt/mhrn-backport/
COPY --from=builder /build/pillow-backport/build-receipt.json /opt/mhrn-backport/build-receipt.json
RUN python -I scripts/security/pillow_backport/install_guard.py install-attested --output /opt/mhrn-backport
ENV PIP_CONSTRAINT=/opt/mhrn-backport/pillow-constraint.txt

# Copy built project wheel from builder, constrained to exact verified Pillow.
COPY --from=builder /build/dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl && rm /tmp/*.whl \
    && python -I scripts/security/pillow_backport/install_guard.py verify-attested --output /opt/mhrn-backport

# Copy source code (for editable imports)
COPY src/ src/
COPY configs/ configs/
COPY scripts/ scripts/
COPY research/ research/
COPY docs/ docs/
COPY project_identity.json NAMING.md README.md ./

# Public instrument bytes only; the response collector and private data stay separate.
COPY review_portal/catalogue.py review_portal/catalogue.py
RUN python -c "from pathlib import Path; from src.dashboard.external_review import build_external_review_status; status = build_external_review_status(Path('/app')); assert status['available'], status"

# Expose dashboard port
EXPOSE 8767

# Hugging Face Spaces starts the integrated dashboard from this command.
CMD ["python", "-m", "src.main", "--config", "configs/poc_config.yaml", "--dashboard-host", "0.0.0.0", "--dashboard-port", "8767"]
