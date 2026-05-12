export interface Store {
  id: string;
  name: string;
  address: string | null;
  created_at: string;
}

export interface Merchandiser {
  id: string;
  telegram_id: number;
  username: string | null;
  full_name: string | null;
  display_name: string;
}

export interface ProductResult {
  brand: string | null;
  product_name: string | null;
  category: string | null;
  total_facings: number | null;
  shelf_level: string | null;
  confidence: string | null;
}

export interface CheckListItem {
  id: string;
  store_id: string | null;
  merchandiser_id: string | null;
  photo_path: string;
  photo_quality: string | null;
  status: string;
  created_at: string;
  processed_at: string | null;
  product_count: number;
  store: Store | null;
  merchandiser: Merchandiser | null;
}

export interface CheckDetail extends CheckListItem {
  photo_issues: string[];
  recognition_raw: unknown;
  error_message: string | null;
  products: ProductResult[];
}
