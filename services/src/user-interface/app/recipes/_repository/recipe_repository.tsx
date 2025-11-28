import { BASE_URL } from "@/config";
import { formatISO } from "date-fns";

export async function getRecipes(page: number,
  size: number) {
  // Get recipes

  const params = new URLSearchParams({
    page: page.toString(),
    size: size.toString()
  });

  let response;

  const url = `${BASE_URL}/recipes/?${params.toString()}`
  console.log("[getRecipes] Fetching from:", url) 

  try {
    response = await fetch(url, {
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


export async function getRecipe(recipeId: string) {
  // Get recipe
  let response;
  try {
    response = await fetch(`${BASE_URL}/recipes/${recipeId}`, {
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

export async function createRecipe(formData: FormData) {
  // Create recipe using form data
  let file_upload_response;
  try {
    file_upload_response = await fetch(`${BASE_URL}/recipes/form`, {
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

export async function updateRecipe(id: string, formData: FormData) {
  // Update recipe using form data
  let file_upload_response;
  try {
    file_upload_response = await fetch(`${BASE_URL}/recipes/form/${id}`, {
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

export async function activityChangeRecipe(recipe_id: string, isActive: boolean) {
  // Change the validity of a recipe
  let response;
  try {
    response = await fetch(`${BASE_URL}/recipes/${recipe_id}`, {
      method: 'PUT',
      headers: {
        'Accept': 'application/json',
        'Content-Type': 'application/json'
      },
      cache: "no-store",
      body: JSON.stringify({
        active: isActive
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
