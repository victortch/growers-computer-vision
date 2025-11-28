import { BASE_URL } from "@/config";
import { formatISO } from "date-fns";

import { type Reading } from "../../dashboard_repository";


export default interface SampleDashboardData {
    today_total: Reading;
    current_month_total: Reading;
    monthly_percent_change_total: number;
}

export async function fetchSampleDashboardData() {
    // Fetch data from your API here.
    try {
        const response = await fetch(`${BASE_URL}/sample/dashboard`, {
            method: 'GET',
            headers: {
                'Accept': 'application/json'
            },
            cache: "no-store"
        })
        if (response.status != 200) {
            return null;
        }

        const dashboardData: SampleDashboardData = await response.json()
        return dashboardData
    }
    catch (err) {
        console.error("Fetch failed:", err);
        return null;
    }
}

export async function getSamples(page: number,
  size: number,
  categoryFilter: string | null,
  dateFilter: Date | undefined | null) {
  // Get samples

  const params = new URLSearchParams({
    page: page.toString(),
    size: size.toString()
  });

  if (categoryFilter && categoryFilter !== "") {
    params.append("category_filter", categoryFilter)
  }

  if (dateFilter) {
    const formattedDate = formatISO(dateFilter, { representation: 'date' })
    params.append("date_filter", formattedDate)
  }

  let response;

  try {
    response = await fetch(`${BASE_URL}/sample/?${params.toString()}`, {
      method: 'GET',
      headers: {
        'Accept': 'application/json'
      },
      cache: "no-store"
    })
  }
  catch (error) {
    console.error(error)
  }

  if (response?.status == 401) {
    throw Error()
  }

  if (!response || !response.ok) {
    return []
  }

  return await response.json()
}


export async function getSample(sampleId: string) {
  // Get sample
  let response;
  try {
    response = await fetch(`${BASE_URL}/sample/${sampleId}`, {
      method: 'GET',
      headers: {
        'Accept': 'application/json'
      },
      cache: "no-store"
    })
  }
  catch (error) {
    console.error(error)
  }

  if (response?.status == 401) {
    throw Error()
  }

  if (!response || !response.ok) {
    return null
  }

  return await response.json()

}

export async function createSample(formData: FormData) {
  // Create sample using form data
  let file_upload_response;
  try {
    file_upload_response = await fetch(`${BASE_URL}/sample/form`, {
      method: 'POST',
      body: formData,
    })

  } catch (error) {
    console.error(error)

  }

  if (file_upload_response?.status == 401) {
    throw Error()
  }

  if (!file_upload_response || file_upload_response.status != 200) {
    return null;
  }
  return await file_upload_response.json()


}

export async function updateSample(sample_id: string, formData: FormData) {
  // Update sample using form data
  let file_upload_response;
  try {
    file_upload_response = await fetch(`${BASE_URL}/sample/form/${sample_id}`, {
      method: 'PUT',
      body: formData,
    })
  } catch (error) {
    console.error(error)
  }

  if (file_upload_response?.status == 401) {
    throw Error()
  }

  if (!file_upload_response || file_upload_response.status != 200) {
    return null;
  }

  return await file_upload_response.json()


}

export async function validityChangeSample(sample_id: string, isValid: boolean) {
  let response;
  try {
    response = await fetch(`${BASE_URL}/sample/${sample_id}`, {
      method: 'PUT',
      headers: {
        'Accept': 'application/json',
        'Content-Type': 'application/json'
      },
      cache: "no-store",
      body: JSON.stringify({
        valid: isValid
      })
    })
  }
  catch (error) {
    console.error(error)
  }

  if (response?.status == 401) {
    throw Error()
  }

  if (!response || response.status != 200) {
    return false
  }


  return true
}

export async function downloadExport() {
  let response;
  try {
    response = await fetch(`${BASE_URL}/export/sample`, {
      method: 'GET',
      headers: {
        'Accept': 'text/csv'
      },
      cache: "no-store"
    })
  } catch (error) {
    console.error(error)
  }

  if (response?.status == 401) {
    throw Error()
  }

  if (!response || response.status != 200) {
    return;
  }

  return response.blob()
}
