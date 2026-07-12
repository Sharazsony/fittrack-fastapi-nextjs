"use client";

import { useContext, useEffect, useState } from "react";
import axios from "axios";
import Link from "next/link";
import AuthContext from "../context/AuthContext";
import ProtectedRoute from "../components/ProtectedRoute";
import { subscribeLiveEvent } from "../lib/liveEventBus";

const API_BASE_URL = "http://localhost:8000";

type Challenge = {
  id: number;
  title: string;
  description: string;
  username?: string;
  created_at?: string;
};

type LiveChallengePayload = Challenge;

function upsertChallenge(current: Challenge[], incoming: LiveChallengePayload): Challenge[] {
  const incomingId = Number(incoming.id);
  if (!Number.isFinite(incomingId)) {
    return current;
  }

  return [incoming, ...current.filter((challenge) => Number(challenge.id) !== incomingId)];
}

export default function ChallengesPage() {
  const { user, logout } = useContext(AuthContext);
  const [challenges, setChallenges] = useState<Challenge[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) return;

    const fetchChallenges = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/challenges/`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        const fetchedChallenges = Array.isArray(response.data) ? response.data : [];
        const dedupedChallenges = fetchedChallenges.reduce<Challenge[]>((accumulator, challenge) => {
          if (accumulator.some((item) => Number(item.id) === Number(challenge.id))) {
            return accumulator;
          }
          return [...accumulator, challenge];
        }, []);
        setChallenges(dedupedChallenges);
      } catch (err) {
        setError("Unable to load challenges right now.");
      }
    };

    fetchChallenges();
  }, [user]);

  useEffect(() => {
    const unsubscribeCreated = subscribeLiveEvent("challenge_created", (payload: LiveChallengePayload) => {
      setChallenges((current) => upsertChallenge(current, payload));
    });

    const unsubscribeDeleted = subscribeLiveEvent("challenge_deleted", (payload: { id: number }) => {
      setChallenges((current) => current.filter((challenge) => challenge.id !== payload.id));
    });

    return () => {
      unsubscribeCreated();
      unsubscribeDeleted();
    };
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    const token = localStorage.getItem("token");
    if (!token) return;

    setLoading(true);
    setError("");

    try {
      const response = await axios.post(
        `${API_BASE_URL}/challenges/`,
        { title, description },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      setChallenges((current) => upsertChallenge(current, response.data));
      setTitle("");
      setDescription("");
    } catch (err) {
      setError("Could not create challenge.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <ProtectedRoute>
      <div className="container py-4">
        <div className="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h1 className="h3 mb-1">Daily Challenges</h1>
            <p className="text-muted mb-0">Add your daily challenge cards and track what you completed.</p>
          </div>
          <div className="d-flex gap-2">
            <Link href="/" className="btn btn-outline-secondary btn-sm">
              Back to Home
            </Link>
            <button className="btn btn-outline-danger btn-sm" onClick={logout}>
              Logout
            </button>
          </div>
        </div>

        {error ? <div className="alert alert-danger">{error}</div> : null}

        <div className="card shadow-sm mb-4">
          <div className="card-body">
            <h2 className="h5">Create a Challenge</h2>
            <form onSubmit={handleCreate} className="row g-3">
              <div className="col-12 col-md-6">
                <label className="form-label">Title</label>
                <input
                  className="form-control"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="Day 1"
                  required
                />
              </div>
              <div className="col-12 col-md-6">
                <label className="form-label">Description</label>
                <input
                  className="form-control"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="What did you complete today?"
                  required
                />
              </div>
              <div className="col-12">
                <button className="btn btn-primary" type="submit" disabled={loading}>
                  {loading ? "Saving..." : "Add Challenge"}
                </button>
              </div>
            </form>
          </div>
        </div>

        <div className="row g-3">
          {challenges.map((challenge) => (
            <div key={challenge.id} className="col-12 col-md-6 col-lg-4">
              <div className="card h-100 shadow-sm">
                <div className="card-body">
                  <h3 className="h6 mb-2">{challenge.title}</h3>
                  <p className="text-muted mb-0">{challenge.description}</p>
                  <p className="text-muted small mt-2 mb-0">posted by {challenge.username || "unknown"}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </ProtectedRoute>
  );
}
