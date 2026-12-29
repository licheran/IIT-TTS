import { Popover } from 'radix-ui'
import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Select } from '@/components/ui/field'
import { HOURS, minuteChoices, normaliseTime } from './time'

/**
 * The button beside a time field and the panel it opens, with an hour and a minute list. It only
 * writes text into the field; typing there works as well.
 */
export function TimePicker({
  label,
  value,
  used,
  open,
  onOpenChange,
  onPick,
}: {
  label: string
  value: string
  /** The times the column already holds, which set the minute step. */
  used: string[]
  open: boolean
  onOpenChange: (open: boolean) => void
  onPick: (time: string) => void
}) {
  const current = normaliseTime(value)
  const [hour, setHour] = useState<string | null>(null)
  const [minute, setMinute] = useState<string | null>(null)
  const shownHour = hour ?? current?.slice(0, 2) ?? ''
  const shownMinute = minute ?? current?.slice(3) ?? ''
  const minutes = minuteChoices(used)
  // A typed minute that is not on the step stays choosable.
  const offered =
    shownMinute && !minutes.includes(shownMinute) ? [shownMinute, ...minutes] : minutes

  const change = (next: boolean) => {
    setHour(null)
    setMinute(null)
    onOpenChange(next)
  }
  return (
    <Popover.Root open={open} onOpenChange={change}>
      <Popover.Trigger asChild>
        <button
          type="button"
          aria-label={`Pick ${label}`}
          className="h-full shrink-0 rounded px-1 text-xs text-neutral-700 hover:bg-neutral-200"
        >
          ▾
        </button>
      </Popover.Trigger>
      <Popover.Portal>
        <Popover.Content
          role="dialog"
          aria-label={`Time for ${label}`}
          sideOffset={4}
          collisionPadding={8}
          className="z-50 flex items-center gap-1 rounded-control border border-neutral-300 bg-white p-2 text-sm shadow-lg"
          onKeyDown={(e) => e.stopPropagation()}
        >
          <Select
            size="sm"
            aria-label="Hour"
            value={shownHour}
            onChange={(e) => {
              setHour(e.target.value)
              onPick(`${e.target.value}:${shownMinute || '00'}`)
            }}
          >
            <option value="" disabled>
              HH
            </option>
            {HOURS.map((h) => (
              <option key={h} value={h}>
                {h}
              </option>
            ))}
          </Select>
          <span aria-hidden>:</span>
          <Select
            size="sm"
            aria-label="Minute"
            value={shownMinute}
            onChange={(e) => {
              setMinute(e.target.value)
              if (shownHour) onPick(`${shownHour}:${e.target.value}`)
            }}
          >
            <option value="" disabled>
              MM
            </option>
            {offered.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </Select>
          <Button size="sm" variant="primary" onClick={() => change(false)}>
            Done
          </Button>
        </Popover.Content>
      </Popover.Portal>
    </Popover.Root>
  )
}
