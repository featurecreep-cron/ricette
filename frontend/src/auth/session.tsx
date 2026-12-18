import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";

import { dataOf } from "../api/fetcher";
import { type Instance, type Me, instance as getInstance, me as getMe } from "../api/generated";
import { auth, type AuthUser } from "./allauth";

export type { Instance, Me };

export interface Session {
  loading: boolean;
  user: AuthUser | null;
  /** The signed-in person as ricette knows them: name, household, whether a new password is due. */
  me: Me | null;
  instance: Instance;
  /** Re-reads the session, the person and the instance from the server. */
  refresh: () => Promise<void>;
}

const CLOSED: Instance = { signup_open: false, email_enabled: false };
const SessionContext = createContext<Session | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<Omit<Session, "refresh">>({
    loading: true,
    user: null,
    me: null,
    instance: CLOSED,
  });

  const refresh = useCallback(async () => {
    const [session, instance] = await Promise.all([
      auth.session().catch(() => null),
      getInstance()
        .then((response) => dataOf(response) ?? CLOSED)
        .catch(() => CLOSED),
    ]);
    const user = session?.authenticated ? session.user : null;
    const me = user
      ? await getMe()
          .then((response) => dataOf(response) ?? null)
          .catch(() => null)
      : null;
    setState({ loading: false, user, me, instance });
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  return <SessionContext.Provider value={{ ...state, refresh }}>{children}</SessionContext.Provider>;
}

export function useSession(): Session {
  const session = useContext(SessionContext);
  if (!session) throw new Error("useSession outside SessionProvider");
  return session;
}
