# Read a dashboard specification

A document names a root element and a flat map of elements. Children are
ordered IDs. Multiple parents can refer to the same ID. The parser keeps
display data separate from graph edges.

```json
{
  "title": "Build",
  "version": "1.0",
  "root": "result",
  "elements": {
    "result": {
      "type": "Text",
      "props": { "children": { "$data": "build.result" } }
    }
  }
}
```

Call the parser from a function that can propagate `eddatui.SpecError`.
A malformed document fails with a byte offset or field name. A well-formed
document can still have graph errors.

```blood
let spec = eddatui.parse_spec(source)?
let catalogue = eddatui.base_catalogue()
let issues = spec.validate(catalogue)
let normalized = spec.encode()
```

The [parser](../pkg/eddatui/spec.blood) keeps strings, numbers, booleans,
nulls, arrays and objects as `std.json.Value` in props. A missing `props`
object or `children` list becomes empty. The optional description and
visibility condition are omitted on output when absent or null. Unknown
schema fields are ignored. Member order and whitespace have no meaning.

Each occurrence of an element ID must have the correct shape. The last
occurrence wins for element IDs and for keys in JSON display data, including
nested objects. Repeating a known schema field, such as `root` or an
element's `type`, is a parse error.

The [validator](../pkg/eddatui/spec_validate.blood) returns a vector of
`SpecIssue` values. An empty vector means that the root and every child
exist, every component is in the supplied case-sensitive catalogue, no
Stack has more than 512 children and no cycle was found. Repeated references
count toward the Stack limit. Validation visits detached elements too and
reports one closed path if it finds a cycle. The graph walk uses an explicit
stack, independently of the standard decoder's JSON nesting limit.

Use `catalogue.insert("MyComponent")` before validation to accept a custom
name. Name recognition alone provides no renderer. Missing display props
and unresolved data references are allowed. [Binding, display sanitisation
and rendering](binding.md) happen separately. Treat values and diagnostics as untrusted
text before showing them in a terminal.

## Reproduce the checks

After [workspace setup](../README.md#run-the-example), run
`blood test -k spec_parse`. The parser takes a string.
Its tests read the four JSON files copied without changes from the
[eddacraft-tui 0.6.0 fixtures](https://github.com/eddacraft/eddacraft-tui/tree/694ef32d9cdef586d4d8a3bcb242318320c90c07/tests/fixtures/json_render).
See [attribution and licence details](attribution.md). To compare the
fixtures with a sibling Rust checkout, run the following from the Blood
repository root.

```sh
rev=694ef32d9cdef586d4d8a3bcb242318320c90c07
for fixture in tests/fixtures/json_render/*.json; do
  git -C ../eddacraft-tui show "${rev}:$fixture" | cmp - "$fixture" || exit 1
done
```
