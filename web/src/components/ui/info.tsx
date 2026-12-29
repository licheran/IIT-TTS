import { Tooltip } from 'radix-ui'
import { memo } from 'react'

export interface FieldInfo {
  /** One sentence saying what the value means. */
  help: string
  /** The format, whether it is required, the default, what it refers to. */
  facts: string[]
}

/** The whole text of a field's help, for `aria-describedby` and for tests. */
export const infoText = (info: FieldInfo): string => [info.help, ...info.facts].join(' ')

/**
 * The small "i" that explains a field or a table. It opens on hover and on keyboard focus.
 * Memoised: the table renders on every scroll frame, and its icons do not change.
 */
export const InfoTip = memo(function InfoTip({
  about,
  info,
  tabIndex,
}: {
  about: string
  info: FieldInfo
  tabIndex?: number
}) {
  return (
    <Tooltip.Provider delayDuration={200}>
      <Tooltip.Root>
        <Tooltip.Trigger asChild>
          <button
            type="button"
            tabIndex={tabIndex}
            aria-label={`About ${about}`}
            className="inline-flex h-4 w-4 shrink-0 items-center justify-center rounded-full border border-neutral-400 text-[10px] leading-none font-semibold text-neutral-600 hover:bg-neutral-200 focus-visible:outline-2 focus-visible:outline-focus"
          >
            i
          </button>
        </Tooltip.Trigger>
        <Tooltip.Portal>
          <Tooltip.Content
            side="bottom"
            sideOffset={4}
            collisionPadding={8}
            className="z-50 max-w-72 rounded-control border border-neutral-300 bg-white p-2 text-xs font-normal normal-case shadow-lg"
          >
            <p>{info.help}</p>
            {info.facts.map((fact) => (
              <p key={fact} className="text-neutral-600">
                {fact}
              </p>
            ))}
          </Tooltip.Content>
        </Tooltip.Portal>
      </Tooltip.Root>
    </Tooltip.Provider>
  )
})
