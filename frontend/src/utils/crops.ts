export interface CropCategory {
  category: string;
  crops: string[];
}

export const CROP_CATEGORIES: CropCategory[] = [
  {
    category: 'Cereals & Millets',
    crops: ['Rice', 'Wheat', 'Maize', 'Sorghum (Jowar)', 'Pearl Millet (Bajra)', 'Finger Millet (Ragi)', 'Barley'],
  },
  {
    category: 'Pulses & Legumes',
    crops: ['Pigeon Pea (Red Gram)', 'Chickpea (Bengal Gram)', 'Green Gram (Moong)', 'Black Gram (Urad)', 'Lentil (Masoor)', 'Soybean', 'Cowpea'],
  },
  {
    category: 'Oilseeds',
    crops: ['Groundnut', 'Mustard / Rapeseed', 'Sunflower', 'Sesame (Til)', 'Castor', 'Safflower', 'Linseed'],
  },
  {
    category: 'Fibre & Cash Crops',
    crops: ['Cotton', 'Sugarcane', 'Jute', 'Tobacco'],
  },
  {
    category: 'Vegetables',
    crops: ['Tomato', 'Onion', 'Potato', 'Brinjal (Eggplant)', 'Okra (Bhindi)', 'Cabbage', 'Cauliflower', 'Chilli', 'Capsicum', 'Cucumber', 'Bitter Gourd', 'Pumpkin', 'Carrot', 'Spinach'],
  },
  {
    category: 'Fruits & Orchards',
    crops: ['Mango', 'Banana', 'Citrus (Lemon/Orange)', 'Grapes', 'Pomegranate', 'Papaya', 'Guava', 'Apple', 'Watermelon', 'Muskmelon'],
  },
  {
    category: 'Spices & Plantation',
    crops: ['Turmeric', 'Ginger', 'Garlic', 'Coriander', 'Cumin', 'Cardamom', 'Black Pepper', 'Tea', 'Coffee', 'Coconut', 'Arecanut'],
  },
  {
    category: 'Flowers, Fodder & Specialty',
    crops: ['Marigold', 'Rose', 'Jasmine', 'Fodder Sorghum', 'Lucerne (Alfalfa)', 'Other / Custom Crop'],
  },
];

export const ALL_CROPS: string[] = Array.from(
  new Set(CROP_CATEGORIES.flatMap((c) => c.crops))
);
