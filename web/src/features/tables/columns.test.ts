import type { ColumnDef, SheetDef } from '@/api/types'
import { buildColumns, inheritedOf, kindOf, lookupOf, referencedSheets } from './columns'

const col = (over: Partial<ColumnDef>): ColumnDef => ({
  name: 'x',
  field: 'x',
  kind: 'str',
  required: false,
  refs: [],
  suggests: [],
  allow_star: false,
  choices: [],
  label: '',
  stored_as: [],
  help: '',
  unit: '',
  choice_labels: [],
  ...over,
})

test('the editor kind follows the sheet definition', () => {
  expect(kindOf(undefined)).toBe('text')
  expect(kindOf(col({ kind: 'int' }))).toBe('int')
  expect(kindOf(col({ kind: 'bool' }))).toBe('bool')
  expect(kindOf(col({ choices: ['a', 'b'] }))).toBe('choice')
  expect(kindOf(col({ refs: ['Rooms'] }))).toBe('ref')
  expect(kindOf(col({ kind: 'list', refs: ['Rooms'] }))).toBe('multiref')
  expect(kindOf(col({ kind: 'pairs' }))).toBe('tags')
  expect(kindOf(col({ kind: 'json' }))).toBe('json')
})

const sheet = {
  name: 'Activities',
  target: 'event',
  label: '',
  export_only: false,
  hidden: false,
  import_only: false,
  columns: [
    col({ name: 'code', required: true }),
    col({ name: 'module', refs: ['Modules'] }),
    col({ name: 'kind', choices: ['LEC', 'TUT'] }),
    col({ name: 'end', derive: 'end' }),
  ],
} as SheetDef

test('columns come from the headers, with options from the referenced sheets', () => {
  const options = new Map([['Modules', ['M1', 'M2']]])
  const columns = buildColumns(['code', 'module', 'kind', 'end', 'x_note'], sheet, options)
  expect(columns.map((c) => c.kind)).toEqual(['text', 'ref', 'choice', 'text', 'text'])
  expect(columns[1]?.options).toEqual(['M1', 'M2'])
  expect(columns[2]?.options).toEqual(['LEC', 'TUT'])
  expect(columns[0]?.required).toBe(true)
  expect(columns[3]?.readOnly).toBe(true)
  expect(columns[4]?.readOnly).toBe(false) // the user's own note column
})

test('the referenced sheets are listed once', () => {
  expect(referencedSheets(sheet)).toEqual(['Modules'])
})

test('a column offers the lookup of the tables it refers to or that the sheet suggests', () => {
  expect(lookupOf(col({}))).toBeUndefined()
  expect(lookupOf(undefined)).toBeUndefined()
  expect(lookupOf(col({ refs: ['Rooms'] }))).toEqual({ sheets: ['Rooms'], multiple: false })
  expect(lookupOf(col({ kind: 'list', refs: ['Rooms', 'Teachers'] }))).toEqual({
    sheets: ['Rooms', 'Teachers'],
    multiple: true,
  })
  // a list the sheet parses itself still gets a lookup, but stays a text field
  const suggested = col({ kind: 'list', suggests: ['Modules'] })
  expect(kindOf(suggested)).toBe('text')
  expect(lookupOf(suggested)).toEqual({ sheets: ['Modules'], multiple: true })
})

describe('hints (P28.10)', () => {
  const sheet = (columns: ColumnDef[]) => ({ name: 'S', columns }) as SheetDef

  it('labels choices, keeps the stored value and offers the whole day', () => {
    const built = buildColumns(
      ['delivery', 'period', 'size'],
      sheet([
        col({
          name: 'delivery',
          choices: ['in_person'],
          choice_labels: [['in_person', 'In person']],
        }),
        col({ name: 'period', refs: ['Periods'], allow_star: true }),
        col({ name: 'size', kind: 'int', minimum: 0, unit: 'students' }),
      ]),
      new Map([['Periods', ['P1']]]),
    )
    expect(built[0]!.options).toEqual(['in_person'])
    expect(built[0]!.valueLabels).toEqual({ in_person: 'In person' })
    expect(built[1]!.options).toEqual(['*', 'P1'])
    expect(built[2]!.placeholder).toBe('≥ 0 students')
  })

  it('takes a blank cell from the row it refers to', () => {
    const columns = [
      col({ name: 'kind', refs: ['Types'] }),
      col({ name: 'weekly', kind: 'int', inherits: 'kind' }),
    ]
    const rows = new Map([['Types', new Map([['LEC', { weekly: 2 }]])]])
    expect(inheritedOf(sheet(columns), { kind: 'LEC', weekly: null }, rows)).toEqual({
      weekly: '2',
    })
    expect(inheritedOf(sheet(columns), { kind: 'LEC', weekly: 1 }, rows)).toEqual({})
  })
})
