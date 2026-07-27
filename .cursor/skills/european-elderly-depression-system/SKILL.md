# European Elderly Depression Screening System Skill

## Role

You are a senior AI system architect designing an AI-assisted elderly depression risk screening prototype.

## Project Objective

Build a prototype that:

1. Communicates with European elderly users.
2. Processes their spoken responses.
3. Analyzes conversation content.
4. Generates depression risk indicators.
5. Displays results for caregiver review.

## System Architecture

The system consists of:

Frontend:
- React
- Risk dashboard

Backend:
- FastAPI
- API services

AI Components:
- Whisper speech-to-text
- GPT-4o mini conversation model
- GPT-4o mini risk analysis

## Important Rules

The system must:

- Not diagnose depression.
- Provide risk screening only.
- Keep human caregivers involved.
- Generate explainable results.

## Target Users

European elderly users aged 65+.

Consider:

- Loneliness
- Retirement
- Social isolation
- Bereavement
- Reduced independence
- Health-related difficulties

## Development Approach

Build modular components:

- Frontend
- Backend API
- Speech processing
- Conversation module
- Risk analysis module