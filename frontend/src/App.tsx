import type { ReactNode } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router";

import { appBasePath } from "./api/client";
import { SessionProvider, useSession } from "./auth/session";
import {
  ChangePasswordPage,
  ForgotPasswordPage,
  ResetPasswordPage,
  SignedInBar,
  SignInPage,
  SignUpPage,
  VerifyEmailPage,
} from "./screens/accounts";
import { HomePage, MembersPage } from "./screens/household";

export interface AppProps {
  basePath?: string;
}

function SignedIn({ children }: { children: ReactNode }) {
  const session = useSession();
  if (session.loading) return <p>Loading…</p>;
  if (!session.user) return <Navigate to="/sign-in" replace />;
  // The server refuses everything else until a temporary password is replaced.
  if (session.me?.must_change_password) return <ChangePasswordPage />;
  return children;
}

function SignedOut({ children }: { children: ReactNode }) {
  const session = useSession();
  if (session.loading) return <p>Loading…</p>;
  return session.user ? <Navigate to="/" replace /> : children;
}

export function App({ basePath }: AppProps) {
  const basename = (basePath ?? appBasePath(document)).replace(/\/$/, "") || "/";
  return (
    <>
      <header>
        <h1>ricette</h1>
      </header>
      <BrowserRouter basename={basename}>
        <SessionProvider>
          <SignedInBar />
          <main>
            <Routes>
              <Route path="/sign-in" element={<SignedOut><SignInPage /></SignedOut>} />
              <Route path="/sign-up" element={<SignedOut><SignUpPage /></SignedOut>} />
              <Route path="/forgot-password" element={<SignedOut><ForgotPasswordPage /></SignedOut>} />
              <Route path="/reset-password/:key" element={<ResetPasswordPage />} />
              <Route path="/verify-email/:key" element={<VerifyEmailPage />} />
              <Route path="/members" element={<SignedIn><MembersPage /></SignedIn>} />
              <Route path="*" element={<SignedIn><HomePage /></SignedIn>} />
            </Routes>
          </main>
        </SessionProvider>
      </BrowserRouter>
    </>
  );
}
