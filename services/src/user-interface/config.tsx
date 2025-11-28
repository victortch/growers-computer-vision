import { env } from "next-runtime-env";

const BACKEND_URL = env('NEXT_PUBLIC_SMARTLAB_API') || "https://localhost"
const CLUSTER_BASE_URL = process.env.NEXT_CLUSTER_SMARTLAB_API || "http:/localhost"

export const 
       BASE_URL = `${BACKEND_URL}/api`,
       CLUSTER_BACKEND_URL = `${CLUSTER_BASE_URL}/api`

