"use client";

import { useEffect, useState } from "react";
import useLiveSync from "../hooks/useLiveSync";
import { subscribeLiveEvent } from "../lib/liveEventBus";

export default function LiveNotifications() {
  const [toasts, setToasts] = useState([]);

  useEffect(() => {
    const unsubscribe = subscribeLiveEvent("challenge_created", (payload) => {
      const message = payload?.username
        ? `${payload.username} added a challenge: ${payload.title}`
        : `A new challenge was added: ${payload.title}`;

      const id = Date.now() + Math.random();
      setToasts((current) => [...current, { id, message }]);

      window.setTimeout(() => {
        setToasts((current) => current.filter((toast) => toast.id !== id));
      }, 4000);
    });

    return () => unsubscribe();
  }, []);

  useLiveSync({
    onWorkoutCreated: () => {},
    onRoutineCreated: () => {},
    onChallengeCreated: () => {},
    onChallengeDeleted: () => {},
  });

  return (
    <div className="position-fixed top-0 end-0 p-3" style={{ zIndex: 1050 }}>
      {toasts.map((toast) => (
        <div key={toast.id} className="toast show align-items-center text-bg-primary border-0 mb-2">
          <div className="d-flex">
            <div className="toast-body">{toast.message}</div>
          </div>
        </div>
      ))}
    </div>
  );
}
