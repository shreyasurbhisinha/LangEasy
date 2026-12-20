const LANGUAGE_NAMES: Record<string, string> = {
  en: "English",
  fr: "French",
  de: "German",
}

export function languageName(code: string): string {
  return LANGUAGE_NAMES[code] ?? code.toUpperCase()
}

export function languagePairLabel(explanation: string, target: string): string {
  return `${languageName(explanation)} to ${languageName(target)}`
}
