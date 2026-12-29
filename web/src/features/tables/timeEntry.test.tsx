import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import { DataTable, type DataColumn } from '@/components/DataTable'
import { EntryRow } from './EntryRow'

const columns: DataColumn[] = [
  { id: 'code', header: 'code', kind: 'text', required: true },
  { id: 'start', header: 'start', kind: 'time', required: true, options: ['08:30'] },
  { id: 'end', header: 'end', kind: 'time', required: true, after: 'start' },
]

const entry = (onSubmit: (values: Record<string, unknown>) => Promise<unknown>) =>
  render(
    <EntryRow
      label="Periods"
      columns={columns}
      template="1fr 1fr 1fr"
      hasActions={false}
      onSubmit={onSubmit}
    />,
  )

test('a wrong time is explained before anything is saved', async () => {
  const onSubmit = vi.fn(() => Promise.resolve())
  const user = userEvent.setup()
  entry(onSubmit)
  await user.type(screen.getByLabelText('New start (required)'), '9.30{Enter}')
  expect(screen.getByRole('alert')).toHaveTextContent(
    '"9.30" is not a time; use HH:MM, 24-hour, for example 09:30',
  )
  expect(onSubmit).not.toHaveBeenCalled()
})

test('a short hour is completed and the end must be after the start', async () => {
  const onSubmit = vi.fn(() => Promise.resolve())
  const user = userEvent.setup()
  entry(onSubmit)
  await user.type(screen.getByLabelText('New code (required)'), 'P1')
  await user.type(screen.getByLabelText('New start (required)'), '9:30')
  await user.type(screen.getByLabelText('New end (required)'), '09:00{Enter}')
  expect(screen.getByRole('alert')).toHaveTextContent('end (09:00) must be after start (09:30)')
  await user.clear(screen.getByLabelText('New end (required)'))
  await user.type(screen.getByLabelText('New end (required)'), '10:30{Enter}')
  expect(onSubmit).toHaveBeenCalledWith({ code: 'P1', start: '09:30', end: '10:30' })
})

test('the picker fills the field, 24-hour, with the step of the times already there', async () => {
  const user = userEvent.setup()
  entry(() => Promise.resolve())
  await user.click(screen.getByRole('button', { name: 'Pick New start (required)' }))
  const panel = screen.getByRole('dialog', { name: 'Time for New start (required)' })
  await user.selectOptions(within(panel).getByLabelText('Hour'), '14')
  const minute = within(panel).getByLabelText('Minute')
  expect(
    within(minute)
      .getAllByRole('option')
      .map((o) => o.textContent),
  ).toEqual(['MM', '00', '30'])
  await user.selectOptions(minute, '30')
  await user.click(within(panel).getByRole('button', { name: 'Done' }))
  expect(screen.getByLabelText('New start (required)')).toHaveValue('14:30')
})

test('editing a cell refuses an end before its start', async () => {
  const onEdit = vi.fn()
  const user = userEvent.setup()
  render(
    <DataTable
      label="Periods"
      columns={columns}
      onEdit={onEdit}
      rows={[{ key: 'P1', values: { code: 'P1', start: '09:30', end: '10:30' } }]}
    />,
  )
  await user.dblClick(screen.getByText('10:30'))
  const field = screen.getByLabelText('end of P1')
  await user.clear(field)
  await user.type(field, '08:00{Enter}')
  expect(screen.getByRole('alert')).toHaveTextContent('must be after start')
  expect(onEdit).not.toHaveBeenCalled()
})
