import {BASE_URL} from "@/config";


export interface Reading {
    reading_date: string;
    value: number;
}

export interface MetricsReading {
    reading_date: string;
    total_value: number;
    avg_frass_value: number;
    avg_ph: number;
    avg_weight_per_larvae: number;
}

export async function fetchDashboardData(selectedDate: string, selectedCategory: string) {
    // Fetch data from your API here.
    try {
        const response = await fetch(`${BASE_URL}/dashboard/?date_str=${selectedDate}&category=${selectedCategory}`, {
            method: 'GET',
            headers: {
                'Accept': 'application/json'
            },
            cache: "no-store"
        })
        if (response.status != 200) {
            return null;
        }

        const weeklyDashboardData: MetricsReading[] = await response.json()
        return weeklyDashboardData
    }
    catch {
        return null;
    }
}
export async function fetchSixMonthsDashboardData(selectedDate: string, selectedCategory: string) {
    // Fetch data from your API here.
    try {
        const response = await fetch(`${BASE_URL}/dashboard/six-months-readings?date_str=${selectedDate}&category=${selectedCategory}`, {
            method: 'GET',
            headers: {
                'Accept': 'application/json'
            },
            cache: "no-store"
        })
        if (response.status != 200) {
            return null;
        }

        const sixMonthsDashboardData: MetricsReading[] = await response.json()
        return sixMonthsDashboardData
    }
    catch {
        return null;
    }
}