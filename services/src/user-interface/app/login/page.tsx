import { LoginForm } from "../components/login_form";


export default function LoginPage() {
  return (
    <div className="flex min-h-svh h-screen flex-col items-center justify-center gap-6 bg-background p-6 md:p-10">
      <div className="w-full max-w-sm">
        <LoginForm />
      </div>
    </div>
  )
}
