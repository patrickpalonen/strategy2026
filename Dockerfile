# Image for the three Maritime agents (gen-agent, ver-agent, coach-agent).
# The same image runs every role; AGENT_ROLE (set per agent on Maritime) picks the job.
# Only core/ and agents/ are copied in: no .env, data/, drafts or answer key ever enter the image.
FROM python:3.15-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY agents/requirements.txt agents/requirements.txt
RUN pip install --no-cache-dir -r agents/requirements.txt

COPY core/ core/
COPY agents/ agents/

ENV PYTHONUNBUFFERED=1 AGENT_DATA_DIR=/data
CMD ["python", "-m", "agents.server"]
