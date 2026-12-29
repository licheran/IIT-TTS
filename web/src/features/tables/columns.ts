import type { DataColumn } from '@/components/DataTable'
import type { ColumnDef, SheetDef } from '@/api/types'

/** The referenced sheets of every column of a sheet, without duplicates. */
export function referencedSheets(sheet: SheetDef): string[] {
  return [...new Set(sheet.columns.flatMap((c) => c.refs))]
}

/** What a person reads for a choice. */
export function labelOf(column: ColumnDef, value: string): string {
  return column.choice_labels.find(([v]) => v === value)?.[1] ?? value
}

/** The hint in an empty number field: the minimum and the unit. */
export function hintOf(column: ColumnDef | undefined): string | undefined {
  if (!column || column.kind !== 'int') return undefined
  const parts = [column.minimum == null ? '' : `≥ ${column.minimum}`, column.unit]
  return parts.filter(Boolean).join(' ') || undefined
}

/** What applies to the blank cells of a row: the values of the row it refers to. */
export function inheritedOf(
  sheet: SheetDef,
  values: Record<string, unknown>,
  refRows: Map<string, Map<string, Record<string, unknown>>>,
): Record<string, string> {
  const found: Record<string, string> = {}
  for (const column of sheet.columns) {
    if (!column.inherits || (values[column.name] ?? '') !== '') continue
    const source = sheet.columns.find((c) => c.name === column.inherits)
    const code = String(values[column.inherits] ?? '')
    for (const name of source?.refs ?? []) {
      const value = refRows.get(name)?.get(code)?.[column.name]
      if (value !== null && value !== undefined && value !== '') found[column.name] = String(value)
    }
  }
  return found
}

/** What the info icon of a column says besides its help: format, need, default, source. */
export function factsOf(column: ColumnDef): string[] {
  const facts: string[] = []
  const format: Partial<Record<ColumnDef['kind'], string>> = {
    int: column.minimum == null ? 'A whole number.' : `A whole number, ${column.minimum} or more.`,
    bool: 'True or false.',
    time: 'A time as HH:MM, 24-hour, for example 09:30.',
    list: 'A list, separated by ;',
    pairs: 'key=value pairs, separated by ;',
    json: 'JSON.',
    selector: 'A selector, for example type:StudentGroup.',
  }
  if (column.choices.length > 0)
    facts.push(`One of: ${column.choices.map((c) => labelOf(column, c)).join(', ')}.`)
  else if (format[column.kind]) facts.push(format[column.kind]!)
  if (column.unit) facts.push(`Counted in ${column.unit}.`)
  if (column.inherits) facts.push(`Blank: the value of the ${column.inherits} row.`)
  if (column.allow_star) facts.push('* means the whole day.')
  if (column.required) facts.push('Required.')
  else if (column.required_when)
    facts.push(`Required when ${column.required_when[0]} is ${column.required_when[1]}.`)
  else facts.push('Optional.')
  if (column.default != null) facts.push(`Default: ${String(column.default)}.`)
  if (column.refs.length > 0) facts.push(`From: ${column.refs.join(', ')}.`)
  return facts
}

/**
 * The earlier tables a sheet needs that are still empty: for each required column that refers to
 * other sheets, those sheets when none of them has a row yet.
 */
export function emptyNeeds(sheet: SheetDef, options: Map<string, string[]>): string[] {
  const needed = sheet.columns.flatMap((c) => {
    const others = c.refs.filter((name) => name !== sheet.name)
    const allEmpty = others.length > 0 && others.every((name) => options.get(name)?.length === 0)
    return c.required && allEmpty ? others : []
  })
  return [...new Set(needed)]
}

/** The editor kind of a column, from the sheet definition (the UI hard-codes no column). */
export function kindOf(column: ColumnDef | undefined): DataColumn['kind'] {
  if (!column) return 'text'
  if (column.choices.length > 0) return 'choice'
  if (column.kind === 'bool') return 'bool'
  if (column.kind === 'int') return 'int'
  if (column.kind === 'time') return 'time'
  if (column.kind === 'pairs') return 'tags'
  if (column.kind === 'json') return 'json'
  if (column.refs.length > 0) return column.kind === 'list' ? 'multiref' : 'ref'
  return 'text'
}

/**
 * Table columns for the headers the server returned: the sheet's defined columns, then the
 * user's `x_` note columns. `options` maps a sheet name to the codes it holds.
 */
/** The tables that help to fill a column: what it refers to, and what the sheet only suggests. */
export function lookupOf(column: ColumnDef | undefined): DataColumn['lookup'] {
  if (!column) return undefined
  const sheets = [...new Set([...column.refs, ...column.suggests])]
  return sheets.length > 0 ? { sheets, multiple: column.kind === 'list' } : undefined
}

export function buildColumns(
  headers: string[],
  sheet: SheetDef,
  options: Map<string, string[]>,
  labels: Record<string, string> = {},
  names: Map<string, string> = new Map(),
): DataColumn[] {
  return headers.map((header) => {
    const def = sheet.columns.find((c) => c.name === header)
    const kind = kindOf(def)
    const choices = def?.choices ?? []
    const refs = def?.refs ?? []
    return {
      id: header,
      header: labels[header] || def?.label || header,
      kind,
      required: def?.required ?? false,
      after: def?.after ?? undefined,
      info: def?.help ? { help: def.help, facts: factsOf(def) } : undefined,
      defaultValue: def?.default ?? null,
      lookup: lookupOf(def),
      placeholder: hintOf(def),
      valueLabels: def && choices.length > 0 ? Object.fromEntries(def.choice_labels) : undefined,
      optionNames: def?.allow_star
        ? { ...Object.fromEntries(names), '*': 'the whole day' }
        : kind === 'ref' || kind === 'multiref'
          ? Object.fromEntries(names)
          : def && choices.length > 0
            ? Object.fromEntries(def.choice_labels)
            : undefined,
      readOnly: def?.derive != null,
      options:
        choices.length > 0
          ? [...choices]
          : [
              ...(def?.allow_star ? ['*'] : []),
              ...new Set(refs.flatMap((sheetName) => options.get(sheetName) ?? [])),
            ],
      width: kind === 'multiref' || kind === 'tags' || kind === 'json' ? 200 : 140,
    }
  })
}
