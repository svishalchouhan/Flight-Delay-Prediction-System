#!/bin/bash
# Deploy to Google Cloud Run

PROJECT_ID="your-gcp-project-id"
REGION="us-central1"
SERVICE_NAME="flight-delay-api"
IMAGE_URL="gcr.io/$PROJECT_ID/$SERVICE_NAME"

echo "Building Docker Image..."
# Normally use Cloud Build or local Docker
# gcloud builds submit --tag $IMAGE_URL

# Alternatively, if building locally:
docker build -t $IMAGE_URL ..
docker push $IMAGE_URL

echo "Deploying to Cloud Run..."
gcloud run deploy $SERVICE_NAME \
  --image $IMAGE_URL \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --port 8000

echo "Deployment complete."
