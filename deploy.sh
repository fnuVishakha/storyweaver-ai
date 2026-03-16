#!/bin/bash
# StoryWeaver AI — Automated Cloud Run Deployment
# Usage: bash deploy.sh

set -e

PROJECT_ID="storyweaver-hackathon-490400"
REGION="us-central1"
SERVICE_NAME="storyweaver-ai"

echo "🚀 Deploying StoryWeaver AI to Google Cloud Run..."

gcloud run deploy $SERVICE_NAME \
  --source . \
  --region $REGION \
  --allow-unauthenticated \
  --memory 2Gi \
  --timeout 300 \
  --project $PROJECT_ID

echo "✅ Deployment complete!"
echo "🌐 Visit: $(gcloud run services describe $SERVICE_NAME --region $REGION --project $PROJECT_ID --format='value(status.url)')"
