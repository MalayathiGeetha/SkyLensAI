import { PropertyEstimate } from "@/store/propertyStore";

export const fetchBackendEstimate = async (params: {
  locality: string;
  area_sqft: number;
  bhk: number;
  bath: number;
  age_years: number;
  property_type: string;
}): Promise<PropertyEstimate> => {

  const res = await fetch("http://127.0.0.1:8000/estimate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });

  if (!res.ok) {
    throw new Error("Backend request failed");
  }

  const data = await res.json();

  return {
    id: `prop_${Date.now()}`,
    ...params,
    predicted_price_lakhs: data.predicted_price_lakhs,
    price_per_sqft: data.predicted_price_lakhs * 100000 / params.area_sqft,

    infra_scores: {
      power: 7, // backend does not return — keep static or remove
      internet: data.infra.internet_quality,
      water: data.infra.water_availability,
      greenery: data.infra.greenery_percent / 10,
      road: data.infra.road_quality / 10,
      schools: data.infra.schools_nearby,
      hospitals: data.infra.hospitals_nearby,
      parks: data.infra.parks_nearby,
      pollution: 10 - (data.infra.noise_level / 10),
      noise: 10 - (data.infra.noise_level / 10),
      building_density: data.infra.building_density,
      metro_distance_km: 2.0, // backend static
      similarity_score: 0.8, // backend does not return
    },

    images: data.images,
    
    future_prices: {
      after_1_year_lakhs: Number((data.predicted_price_lakhs * 1.085).toFixed(2)),
      after_5_years_lakhs: Number((data.predicted_price_lakhs * 1.085 ** 5).toFixed(2)),
      growth_rate: 8.5,
    },

    heatmap: data.explainability.heatmap_data_url,
  };
};

