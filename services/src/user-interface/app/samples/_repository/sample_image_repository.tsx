import { BASE_URL } from "@/config"

export async function updateImage(sample_image_id: string, values: object) {
  let response;
  try {
    response = await fetch(`${BASE_URL}/image/${sample_image_id}`, {
      method: 'PUT',
      headers: {
        'Accept': 'application/json',
        'Content-Type': 'application/json'
      },
      cache: "no-store",
      body: JSON.stringify(values)
    })
  }
  catch (error) {
    console.error(error)
  }

  if (response?.status == 401) {
    throw Error()
  }


  if (!response || response.status != 200) {
    return false;
  }


  return true
}

export function getSampleImageURL(sampleId: string, imageId: string) {
  const imageURL = `${BASE_URL}/sample/${sampleId}/images/${imageId}`
  return imageURL
}
