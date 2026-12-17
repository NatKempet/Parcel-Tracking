export type ParcelStatus = "PENDING" | "PACKED" | "SHIPPED" | "DELIVERED" | "CANCELLED";

export interface Parcel {
  id: number;
  tracking_number: string;
  sender_name: string;
  receiver_name: string;
  destination: string;
  status: ParcelStatus;
  created_at: string;
  updated_at: string;
}

export interface ParcelList {
  items: Parcel[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}
