export type UserRole = 'farmer' | 'expert' | 'researcher' | 'admin';

export interface UserProfile {
  phone?: string;
  district?: string;
  state?: string;
  farm_size_acres?: number;
  primary_crops?: string[];
  organization?: string;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  preferred_language: 'en' | 'te' | 'hi';
  profile?: UserProfile;
}

export interface DetectionObject {
  id: number;
  label: string;
  scientific_name?: string;
  decision_state: 'known_pest' | 'unknown_insect' | 'uncertain_detection' | 'no_insect_detected';
  confidence: number;
  unknown_score: number;
  feature_distance?: number;
  bbox: number[];
}

export interface DetectionSession {
  id: number;
  decision_state: 'known_pest' | 'unknown_insect' | 'uncertain_detection' | 'no_insect_detected';
  crop_type?: string;
  growth_stage?: string;
  district?: string;
  observed_symptoms?: string;
  affected_area_pct?: number;
  inference_latency_ms: number;
  model_version: string;
  is_demo_mode: boolean;
  insect_count: number;
  explanation: string;
  original_image_url: string;
  annotated_image_url?: string;
  created_at: string;
  objects: DetectionObject[];
}

export interface PestEntry {
  id: number;
  class_index: number | null;
  common_name: string;
  scientific_name: string;
  is_supported_model_class: boolean;
  is_beneficial: boolean;
  affected_crops: string[];
  identification_characteristics: string;
  life_cycle: string;
  typical_damage: string;
  symptoms: string;
  monitoring_techniques: string;
  economic_threshold?: string;
  management: {
    preventive_measures: string[];
    cultural_control: string[];
    mechanical_control: string[];
    biological_control: string[];
    chemical_control_notes?: string;
    source_reference: string;
  };
}
