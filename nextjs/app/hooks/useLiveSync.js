"use client";

import { useEffect, useRef } from "react";
import { publishLiveEvent } from "../lib/liveEventBus";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function useLiveSync({ onWorkoutCreated, onRoutineCreated, onChallengeCreated, onChallengeDeleted }) {
  const eventSourceRef = useRef(null);

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) return;

    const url = `${API_BASE_URL}/events?token=${encodeURIComponent(token)}`;
    const eventSource = new EventSource(url);
    eventSourceRef.current = eventSource;

    eventSource.addEventListener("workout_created", (event) => {
      if (onWorkoutCreated) {
        onWorkoutCreated(JSON.parse(event.data));
      }
    });

    eventSource.addEventListener("routine_created", (event) => {
      if (onRoutineCreated) {
        onRoutineCreated(JSON.parse(event.data));
      }
    });

    eventSource.addEventListener("challenge_created", (event) => {
      const payload = JSON.parse(event.data);
      if (onChallengeCreated) {
        onChallengeCreated(payload);
      }
      publishLiveEvent("challenge_created", payload);
    });

    eventSource.addEventListener("challenge_deleted", (event) => {
      const payload = JSON.parse(event.data);
      if (onChallengeDeleted) {
        onChallengeDeleted(payload);
      }
      publishLiveEvent("challenge_deleted", payload);
    });

    return () => {
      eventSource.close();
    };
  }, [onWorkoutCreated, onRoutineCreated, onChallengeCreated, onChallengeDeleted]);

  return eventSourceRef;
}
