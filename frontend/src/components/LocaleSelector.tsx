import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { LocaleOption } from "../types";

const LOCALE_STORAGE_KEY = "wellbeing_locale";

interface LocaleSelectorProps {
  value: string;
  onChange: (locale: string) => void;
}

export function getStoredLocale(): string {
  return sessionStorage.getItem(LOCALE_STORAGE_KEY) || "en-AU";
}

export function storeLocale(locale: string): void {
  sessionStorage.setItem(LOCALE_STORAGE_KEY, locale);
}

export default function LocaleSelector({ value, onChange }: LocaleSelectorProps) {
  const [options, setOptions] = useState<LocaleOption[]>([
    { code: "en-AU", label: "Australia" },
    { code: "en-SG", label: "Singapore" },
  ]);

  useEffect(() => {
    api.listLocales().then(setOptions).catch(() => undefined);
  }, []);

  return (
    <label className="locale-selector">
      <span className="locale-selector-label">Locale</span>
      <select
        value={value}
        onChange={(e) => {
          storeLocale(e.target.value);
          onChange(e.target.value);
        }}
        aria-label="Conversation locale"
      >
        {options.map((option) => (
          <option key={option.code} value={option.code}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}
