import { useAuth } from "../AuthContext.jsx";
import AuthForm from "./AuthForm.jsx";

export default function Login() {
  const { login } = useAuth();
  return (
    <AuthForm title="Welcome back" submitLabel="Log in" onSubmit={(v) => login(v.email, v.password)}
      footer={{ text: "New here?", link: "Create an account", to: "/register" }}
      fields={[{ name: "email", label: "Email", type: "email", autoComplete: "email" },
               { name: "password", label: "Password", type: "password", autoComplete: "current-password" }]} />
  );
}
