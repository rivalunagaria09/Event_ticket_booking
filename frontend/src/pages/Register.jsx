import { useAuth } from "../AuthContext.jsx";
import AuthForm from "./AuthForm.jsx";

export default function Register() {
  const { register } = useAuth();
  return (
    <AuthForm title="Create your account" submitLabel="Register" onSubmit={(v) => register(v.full_name, v.email, v.password)}
      footer={{ text: "Already registered?", link: "Log in", to: "/login" }}
      fields={[{ name: "full_name", label: "Full name", autoComplete: "name" },
               { name: "email", label: "Email", type: "email", autoComplete: "email" },
               { name: "password", label: "Password (min 8 characters)", type: "password", minLength: 8, autoComplete: "new-password" }]} />
  );
}
