import type { FormEvent, ReactNode } from "react";

import type { AuthError } from "../auth/allauth";

export function Field(props: {
  label: string;
  type: "email" | "password" | "text";
  value: string;
  onChange: (value: string) => void;
  autoComplete?: string;
}) {
  return (
    <p>
      <label>
        {props.label}
        <input
          type={props.type}
          value={props.value}
          autoComplete={props.autoComplete}
          required
          onChange={(e) => props.onChange(e.target.value)}
        />
      </label>
    </p>
  );
}

export function Errors({ errors }: { errors: AuthError[] }) {
  if (errors.length === 0) return null;
  return (
    <ul role="alert">
      {errors.map((e, i) => (
        <li key={i}>{e.message}</li>
      ))}
    </ul>
  );
}

export function Form(props: { onSubmit: () => void | Promise<void>; submit: string; busy: boolean; children: ReactNode }) {
  const submit = (event: FormEvent) => {
    event.preventDefault();
    void props.onSubmit();
  };
  return (
    <form onSubmit={submit}>
      {props.children}
      <button type="submit" disabled={props.busy}>
        {props.submit}
      </button>
    </form>
  );
}
