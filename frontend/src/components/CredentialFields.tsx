import { useState } from "react";
import Field from "./Field";
import type { Credentials, FieldErrors } from "../types/api";

interface Props {
  value: Credentials;
  errors: FieldErrors;
  onChange: (value: Credentials) => void;
  newPassword?: boolean; // true on sign-up and Enable Member Account
}

export default function CredentialFields({ value, errors, onChange, newPassword = false }: Props) {
  const [visible, setVisible] = useState(false);
  const tooShort = newPassword && value.password.length > 0 && value.password.length < 8;
  return (
    <>
      <Field label="Email" error={errors.login_email}>
        <input
          type="email"
          value={value.login_email}
          onChange={(e) => onChange({ ...value, login_email: e.target.value })}
          required
          maxLength={100}
          autoComplete="username"
          placeholder="name@example.com"
        />
      </Field>
      <Field label={newPassword ? "Password (at least 8 characters)" : "Password"} error={errors.password}>
        <span className="password-input">
          <input
            type={visible ? "text" : "password"}
            value={value.password}
            onChange={(e) => onChange({ ...value, password: e.target.value })}
            required
            minLength={newPassword ? 8 : undefined}
            autoComplete={newPassword ? "new-password" : "current-password"}
          />
          <button type="button" className="password-toggle" aria-pressed={visible}
            aria-label={visible ? "Hide password" : "Show password"}
            onClick={() => setVisible((v) => !v)}>
            {visible ? "Hide" : "Show"}
          </button>
        </span>
        {newPassword && !errors.password && value.password.length > 0 && (
          <span className={tooShort ? "field-hint warn" : "field-hint good"}>
            {tooShort ? `${8 - value.password.length} more character${value.password.length === 7 ? "" : "s"} needed` : "Length looks good"}
          </span>
        )}
      </Field>
    </>
  );
}
