// Minimal DSH plugin contributed by the hello-bundle example.
// The loader calls apply(ctx) once; the log line makes the contribution visible.
export const name = 'dsh-chapter301-hello'

export function apply(ctx) {
  console.log('[dsh-chapter301-hello] bundle plugin loaded')
  ctx.effect(() => () => console.log('[dsh-chapter301-hello] bundle plugin unloaded'))
}
