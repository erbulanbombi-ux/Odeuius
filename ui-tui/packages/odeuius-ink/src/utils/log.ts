export function logError(error: unknown): void {
  if (!process.env.Odeuius_INK_DEBUG_ERRORS) {
    return
  }

  console.error(error)
}
