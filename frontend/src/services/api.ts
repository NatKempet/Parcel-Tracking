import type { Parcel, ParcelList, ParcelStatus } from "../types";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = typeof data.detail === "string" ? data.detail : "Request failed. Please check your input.";
    throw new Error(message);
  }
  return data as T;
}

export const parcelApi = {
  list(page: number, limit: number, status: string): Promise<ParcelList> {
    const params = new URLSearchParams({ page: String(page), limit: String(limit) });
    if (status) params.set("status", status);
    return request(`/parcels?${params.toString()}`);
  },
  create(payload: {
    tracking_number: string;
    sender_name: string;
    receiver_name: string;
    destination: string;
  }): Promise<Parcel> {
    return request("/parcels", { method: "POST", body: JSON.stringify(payload) });
  },
  updateStatus(id: number, status: ParcelStatus): Promise<Parcel> {
    return request(`/parcels/${id}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
  },
  delete(id: number): Promise<void> {
  return request(`/parcels/${id}`, {
    method: "DELETE",
  });
},
};

