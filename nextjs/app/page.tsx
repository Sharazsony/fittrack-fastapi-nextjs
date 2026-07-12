"use client";

import { useContext, useEffect, useState, type ChangeEvent, type FormEvent } from "react";
import axios from "axios";
import AuthContext from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";

const API_BASE_URL = "http://localhost:8000";

type Workout = {
  id: number;
  name: string;
  description?: string | null;
  user_id?: number;
};

type Routine = {
  id: number;
  name: string;
  description?: string | null;
  user_id?: number;
  workouts?: Workout[];
  workout_ids?: number[];
};

export default function Home() {
  const { user, logout } = useContext(AuthContext);
  const [workouts, setWorkouts] = useState<Workout[]>([]);
  const [routines, setRoutines] = useState<Routine[]>([]);
  const [workoutName, setWorkoutName] = useState("");
  const [workoutDescription, setWorkoutDescription] = useState("");
  const [routineName, setRoutineName] = useState("");
  const [routineDescription, setRoutineDescription] = useState("");
  const [selectedWorkouts, setSelectedWorkouts] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) return;

    const fetchData = async () => {
      try {
        const [workoutsResponse, routinesResponse] = await Promise.all([
          axios.get(`${API_BASE_URL}/workouts`, {
            headers: { Authorization: `Bearer ${token}` },
          }),
          axios.get(`${API_BASE_URL}/routines`, {
            headers: { Authorization: `Bearer ${token}` },
          }),
        ]);

        setWorkouts(workoutsResponse.data || []);
        setRoutines(routinesResponse.data || []);
      } catch (err) {
        if (axios.isAxiosError(err) && err.response?.status === 401) {
          logout();
          return;
        }
        setError("Unable to load workouts and routines right now.");
      }
    };

    fetchData();
  }, [user, logout]);

  const handleCreateWorkout = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const token = localStorage.getItem("token");

    if (!token) return;

    setLoading(true);
    setError("");

    try {
      const response = await axios.post(
        `${API_BASE_URL}/workouts`,
        {
          name: workoutName,
          description: workoutDescription,
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      setWorkouts([response.data, ...workouts]);
      setWorkoutName("");
      setWorkoutDescription("");
    } catch (err) {
      console.error("Failed to create workout", err);
      setError("Could not create workout.");
    } finally {
      setLoading(false);
    }
  };

  const handleCreateRoutine = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const token = localStorage.getItem("token");

    if (!token) return;

    setLoading(true);
    setError("");

    try {
      const response = await axios.post(
        `${API_BASE_URL}/routines`,
        {
          name: routineName,
          description: routineDescription,
          workout_ids: selectedWorkouts,
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      setRoutines([response.data, ...routines]);
      setRoutineName("");
      setRoutineDescription("");
      setSelectedWorkouts([]);
    } catch (err) {
      console.error("Failed to create routine", err);
      setError("Could not create routine.");
    } finally {
      setLoading(false);
    }
  };

  const handleSelectWorkouts = (e: ChangeEvent<HTMLSelectElement>) => {
    const values = Array.from(e.target.selectedOptions, (option) => option.value);
    setSelectedWorkouts(values);
  };

  const handleDeleteWorkout = async (id: number) => {
    const token = localStorage.getItem("token");
    if (!token) return;

    try {
      await axios.delete(`${API_BASE_URL}/workouts/${id}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setWorkouts(workouts.filter((workout) => workout.id !== id));
    } catch (err) {
      console.error("Failed to delete workout", err);
      setError("Could not delete workout.");
    }
  };

  const handleDeleteRoutine = async (id: number) => {
    const token = localStorage.getItem("token");
    if (!token) return;

    try {
      await axios.delete(`${API_BASE_URL}/routines/${id}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      setRoutines(routines.filter((routine) => routine.id !== id));
    } catch (err) {
      console.error("Failed to delete routine", err);
      setError("Could not delete routine.");
    }
  };

  return (
    <ProtectedRoute>
      <div className="container py-4">
        <div className="d-flex justify-content-between align-items-center mb-4">
          <div>
            <h1 className="h3 mb-1">Workout Tracker</h1>
            <p className="text-muted mb-0">Create workouts, group them into routines, and manage them from one place.</p>
          </div>
          <div className="d-flex gap-2">
            <a href="/challenges" className="btn btn-outline-primary btn-sm">
              Daily Challenges
            </a>
            <button className="btn btn-outline-danger btn-sm" onClick={logout}>
              Logout
            </button>
          </div>
        </div>

        {error ? <div className="alert alert-danger">{error}</div> : null}

        <div className="row g-4 mb-4">
          <div className="col-12 col-lg-6">
            <div className="card shadow-sm h-100">
              <div className="card-body">
                <h2 className="h5">Create Workout</h2>
                <form onSubmit={handleCreateWorkout}>
                  <div className="mb-3">
                    <label className="form-label" htmlFor="workoutName">
                      Workout Name
                    </label>
                    <input
                      id="workoutName"
                      className="form-control"
                      value={workoutName}
                      onChange={(e) => setWorkoutName(e.target.value)}
                      required
                    />
                  </div>
                  <div className="mb-3">
                    <label className="form-label" htmlFor="workoutDescription">
                      Description
                    </label>
                    <input
                      id="workoutDescription"
                      className="form-control"
                      value={workoutDescription}
                      onChange={(e) => setWorkoutDescription(e.target.value)}
                      required
                    />
                  </div>
                  <button className="btn btn-primary" type="submit" disabled={loading}>
                    {loading ? "Saving..." : "Create Workout"}
                  </button>
                </form>
              </div>
            </div>
          </div>

          <div className="col-12 col-lg-6">
            <div className="card shadow-sm h-100">
              <div className="card-body">
                <h2 className="h5">Create Routine</h2>
                <form onSubmit={handleCreateRoutine}>
                  <div className="mb-3">
                    <label className="form-label" htmlFor="routineName">
                      Routine Name
                    </label>
                    <input
                      id="routineName"
                      className="form-control"
                      value={routineName}
                      onChange={(e) => setRoutineName(e.target.value)}
                      required
                    />
                  </div>
                  <div className="mb-3">
                    <label className="form-label" htmlFor="routineDescription">
                      Description
                    </label>
                    <input
                      id="routineDescription"
                      className="form-control"
                      value={routineDescription}
                      onChange={(e) => setRoutineDescription(e.target.value)}
                      required
                    />
                  </div>
                  <div className="mb-3">
                    <label className="form-label" htmlFor="workoutsSelect">
                      Select Workouts
                    </label>
                    <select
                      id="workoutsSelect"
                      className="form-select"
                      multiple
                      value={selectedWorkouts}
                      onChange={handleSelectWorkouts}
                    >
                      {workouts.map((workout) => (
                        <option key={workout.id} value={workout.id}>
                          {workout.name}
                        </option>
                      ))}
                    </select>
                  </div>
                  <button className="btn btn-primary" type="submit" disabled={loading}>
                    {loading ? "Saving..." : "Create Routine"}
                  </button>
                </form>
              </div>
            </div>
          </div>
        </div>

        <div className="row g-4">
          <div className="col-12 col-lg-6">
            <div className="card shadow-sm h-100">
              <div className="card-body">
                <h2 className="h5">Your Routines</h2>
                {routines.length === 0 ? (
                  <p className="text-muted mb-0">No routines yet.</p>
                ) : (
                  <div className="row g-3">
                    {routines.map((routine) => (
                      <div className="col-12" key={routine.id}>
                        <div className="border rounded p-3">
                          <div className="d-flex justify-content-between align-items-start gap-3">
                            <div>
                              <h3 className="h6 mb-1">{routine.name}</h3>
                              <p className="text-muted small mb-2">{routine.description}</p>
                            </div>
                            <button
                              className="btn btn-outline-danger btn-sm"
                              onClick={() => handleDeleteRoutine(routine.id)}
                            >
                              Delete
                            </button>
                          </div>
                          <ul className="small mb-0">
                            {(routine.workouts || routine.workout_ids || []).map((workout) => (
                              <li key={typeof workout === "object" ? workout.id : workout}>
                                {typeof workout === "object" ? workout.name : workout}
                              </li>
                            ))}
                          </ul>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>

          <div className="col-12 col-lg-6">
            <div className="card shadow-sm h-100">
              <div className="card-body">
                <h2 className="h5">Your Workouts</h2>
                {workouts.length === 0 ? (
                  <p className="text-muted mb-0">No workouts yet.</p>
                ) : (
                  <div className="row g-3">
                    {workouts.map((workout) => (
                      <div className="col-12" key={workout.id}>
                        <div className="border rounded p-3 d-flex justify-content-between align-items-start gap-3">
                          <div>
                            <h3 className="h6 mb-1">{workout.name}</h3>
                            <p className="text-muted small mb-0">{workout.description}</p>
                          </div>
                          <button
                            className="btn btn-outline-danger btn-sm"
                            onClick={() => handleDeleteWorkout(workout.id)}
                          >
                            Delete
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
