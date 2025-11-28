import {BASE_URL} from "@/config";

export async function getAuth() {
    try {
        const response = await fetch(`${BASE_URL}/microsoft/me`, {
            method: 'GET',
            cache: "no-store",
            credentials: "include", // Ensure credentials (cookies/auth headers) are sent if required
        });

        if (!response.ok) {  // Checks for any non-2xx response
            const errorText = await response.text(); // Extract response body for debugging
            console.error(`Error ${response.status}:`, errorText);
            return null;
        }

        return await response.json(); // Ensure response.json() is awaited
    }
    catch (error) {
        console.error("Network/Fetch Error:", error); // Logs network errors
        return null;
    }
}
