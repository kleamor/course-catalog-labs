import { verifySession } from "@/lib/dal";
import { logout } from "./actions";

export default async function AccountPage() {
  const user = await verifySession();
  return (
    <section className="mx-auto max-w-2xl rounded-3xl border border-emerald-950/10 bg-white/80 p-8 shadow-xl">
      <h1 className="font-serif text-3xl font-bold">Account</h1>
      <p className="mt-3">{user.email} · role: {user.role}</p>
      <form action={logout} className="mt-6">
        <button className="rounded-xl border border-emerald-800 px-4 py-2 font-semibold">Log out</button>
      </form>
    </section>
  );
}
