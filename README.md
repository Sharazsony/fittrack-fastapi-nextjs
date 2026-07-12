# Workout App Feature Guide

## Daily Challenges Feature

This project now includes a Daily Challenges page where users can add challenge cards with a title and description.

## What was added

### Backend
- Created [api/routers/challenges.py](api/routers/challenges.py)
  - Adds endpoints to list and create challenges.
  - Includes a simple SSE-style stream endpoint for future real-time updates.
- Created [api/schemas/challenge.py](api/schemas/challenge.py)
  - Defines the request and response models for challenge cards.
- Updated [api/model.py](api/model.py)
  - Added a Challenge model for storing challenge cards in the database.
- Updated [api/main.py](api/main.py)
  - Registered the challenges router.

### Frontend
- Created [nextjs/app/challenges/page.tsx](nextjs/app/challenges/page.tsx)
  - New page with a card-style UI for adding daily challenges.
  - Users can enter a title and description and save the card.
- Updated [nextjs/app/page.tsx](nextjs/app/page.tsx)
  - Added a button to open the Daily Challenges page from the home page.

## How it works
1. Open the app and go to the home page.
2. Click the Daily Challenges button.
3. Fill in a title and description.
4. Click Add Challenge.
5. The new card appears instantly on the page.

## Notes
- The backend currently uses a simple server-side stream endpoint for future SSE/WebSocket-style real-time updates.
- This version focuses on a clean card-based UI and a working save flow.
- If you want, the next step can be to make the challenge list update live across tabs using SSE.

## Files changed
- [api/model.py](api/model.py)
- [api/main.py](api/main.py)
- [api/routers/challenges.py](api/routers/challenges.py)
- [api/schemas/challenge.py](api/schemas/challenge.py)
- [nextjs/app/challenges/page.tsx](nextjs/app/challenges/page.tsx)
- [nextjs/app/page.tsx](nextjs/app/page.tsx)
