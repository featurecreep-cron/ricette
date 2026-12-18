import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router";

import { dataOf, errorOf } from "../api/fetcher";
import {
  type MemberOut,
  createHousehold,
  createMember,
  householdMembers,
  reissueTemporaryPassword,
} from "../api/generated";
import type { AuthError } from "../auth/allauth";
import { useSession } from "../auth/session";
import { Errors, Field, Form } from "./Form";

type Member = MemberOut;

function problem(error: unknown): AuthError[] {
  const detail = (error as { detail?: unknown } | undefined)?.detail;
  if (typeof detail === "string") return [{ message: detail }];
  return [{ message: "That did not work. Check the details and try again." }];
}

export function HomePage() {
  const session = useSession();
  const household = session.me?.household;
  if (!household) return <CreateHousehold />;
  return (
    <section>
      <h2>{household.name}</h2>
      <p>
        You are this household's {household.role}. <Link to="/members">Members</Link>
      </p>
    </section>
  );
}

function CreateHousehold() {
  const session = useSession();
  const [name, setName] = useState("");
  const [busy, setBusy] = useState(false);
  const [errors, setErrors] = useState<AuthError[]>([]);

  const submit = async () => {
    setBusy(true);
    const error = errorOf(await createHousehold({ name }));
    setBusy(false);
    setErrors(error ? problem(error) : []);
    if (!error) await session.refresh();
  };

  return (
    <section>
      <h2>Create your household</h2>
      <p>Your recipes, plans and lists belong to a household. You will be its owner.</p>
      <Form onSubmit={submit} submit="Create household" busy={busy}>
        <Field label="Household name" type="text" value={name} onChange={setName} />
      </Form>
      <Errors errors={errors} />
    </section>
  );
}

export function MembersPage() {
  const session = useSession();
  const isOwner = session.me?.household?.role === "owner";
  const [members, setMembers] = useState<Member[]>([]);

  const load = useCallback(async () => {
    setMembers(dataOf(await householdMembers()) ?? []);
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <section>
      <h2>Members of {session.me?.household?.name}</h2>
      <ul>
        {members.map((m) => (
          <li key={m.id}>
            {m.name || m.email} ({m.email}) — {m.role}
            {isOwner && m.role === "member" && <ReissuePassword member={m} />}
          </li>
        ))}
      </ul>
      {isOwner && <AddMember onAdded={load} />}
      <p>
        <Link to="/">Back to the household</Link>
      </p>
    </section>
  );
}

function AddMember({ onAdded }: { onAdded: () => Promise<void> }) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [temporary, setTemporary] = useState("");
  const [busy, setBusy] = useState(false);
  const [errors, setErrors] = useState<AuthError[]>([]);

  const submit = async () => {
    setBusy(true);
    const error = errorOf(await createMember({ name, email, temporary_password: temporary }));
    setBusy(false);
    setErrors(error ? problem(error) : []);
    if (!error) {
      setName("");
      setEmail("");
      setTemporary("");
      await onAdded();
    }
  };

  return (
    <>
      <h3>Add a member</h3>
      <p>They sign in with this email and temporary password, then choose their own password.</p>
      <Form onSubmit={submit} submit="Add member" busy={busy}>
        <Field label="Name" type="text" value={name} onChange={setName} />
        <Field label="Email" type="email" value={email} onChange={setEmail} />
        <Field label="Temporary password" type="password" value={temporary} onChange={setTemporary} autoComplete="new-password" />
      </Form>
      <Errors errors={errors} />
    </>
  );
}

function ReissuePassword({ member }: { member: Member }) {
  const [temporary, setTemporary] = useState("");
  const [busy, setBusy] = useState(false);
  const [errors, setErrors] = useState<AuthError[]>([]);
  const [done, setDone] = useState(false);

  const submit = async () => {
    setBusy(true);
    setDone(false);
    const error = errorOf(await reissueTemporaryPassword(member.id, { temporary_password: temporary }));
    setBusy(false);
    setErrors(error ? problem(error) : []);
    if (!error) {
      setTemporary("");
      setDone(true);
    }
  };

  return (
    <>
      <Form onSubmit={submit} submit="Issue temporary password" busy={busy}>
        <Field
          label={`New temporary password for ${member.name || member.email}`}
          type="password"
          value={temporary}
          onChange={setTemporary}
          autoComplete="new-password"
        />
      </Form>
      {done && <p role="status">They must choose a new password when they next sign in.</p>}
      <Errors errors={errors} />
    </>
  );
}
