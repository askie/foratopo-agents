FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml LICENSE ./
COPY skills/foratopo/scripts/foratopo_mcp.py skills/foratopo/scripts/guiji_app.py ./skills/foratopo/scripts/
RUN python -m pip install --no-cache-dir .
USER 65534:65534
CMD ["foratopo-mcp"]
