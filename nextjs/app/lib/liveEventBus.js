const eventBus = typeof window !== "undefined" ? new EventTarget() : null;

export function publishLiveEvent(eventName, payload) {
  if (!eventBus) return;
  eventBus.dispatchEvent(new CustomEvent(eventName, { detail: payload }));
}

export function subscribeLiveEvent(eventName, callback) {
  if (!eventBus) return () => {};

  const handler = (event) => callback(event.detail);
  eventBus.addEventListener(eventName, handler);

  return () => eventBus.removeEventListener(eventName, handler);
}
