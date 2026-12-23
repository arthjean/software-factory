# Recipes

Reference for [`drive-ghidra`](../SKILL.md). Every block was run in a session on Ghidra 12.3 DEV (commit fbc7c88784) with an x86-64 Windows program; `p` is an open program and `f` a function in it. Addresses, registers, and names are examples.

## Contents

- [Structures and signatures](#structures-and-signatures)
- [Tables of function pointers](#tables-of-function-pointers)
- [Variables the decompiler merged](#variables-the-decompiler-merged)
- [Constants, comments, and labels](#constants-comments-and-labels)
- [Call sites and their arguments](#call-sites-and-their-arguments)
- [Raw firmware](#raw-firmware)
- [Go code that Ghidra did not recognize](#go-code-that-ghidra-did-not-recognize)
- [Emulate a function](#emulate-a-function)
- [Patch and export](#patch-and-export)
- [Compare two programs](#compare-two-programs)
- [Hide noise calls](#hide-noise-calls)

## Structures and signatures

```python
from ghidra.app.cmd.function import ApplyFunctionSignatureCmd
from ghidra.app.util.cparser.C import CParser
from ghidra.app.util.parser import FunctionSignatureParser
from ghidra.program.model.data import DataTypeConflictHandler
from ghidra.program.model.symbol import SourceType

def add_type(p, text):
    types = p.getDataTypeManager()
    return types.addDataType(CParser(types).parse(text), DataTypeConflictHandler.REPLACE_HANDLER)

def set_signature(f, text):
    p = f.getProgram()
    signature = FunctionSignatureParser(p.getDataTypeManager(), None).parse(None, text)
    command = ApplyFunctionSignatureCmd(f.getEntryPoint(), signature, SourceType.USER_DEFINED)
    if not command.applyTo(p):
        raise RuntimeError(command.getStatusMsg())

with tx(p):
    add_type(p, "struct License { unsigned int magic; unsigned short version; unsigned short count;"
                " char owner[16]; unsigned long long expiry; int *slots; };")
    set_signature(f, "int check_magic(License *lic)")
print(decompile(f))
```

- `parse` only returns the type. Without `addDataType` it is not in the program.
- `REPLACE_HANDLER` overwrites a type of the same name: use it for your own types, and look for an existing one first in a project the user annotated.
- The signature also renames the function. Write `License *`, not `struct License *`, and leave a space before the name when a pointer is returned (`License * load(int n)`).
- `CParser` applies the alignment of the target compiler. Compare `getLength()` with the size the code allocates.

To get a first draft from how a pointer is used, then name its fields:

```python
from ghidra.app.decompiler.util import FillOutStructureHelper
symbol = next(s for s in high(f).getLocalSymbolMap().getSymbols() if s.isParameter())
draft = FillOutStructureHelper(p, monitor).processStructure(symbol.getHighVariable(), f, True, False, None)
print(draft)
```

It sees only the fields this function touches. Merge the drafts of several functions before you settle the layout.

## Tables of function pointers

```python
from ghidra.program.model.data import ArrayDataType, DataUtilities, PointerDataType
from ghidra.program.model.symbol import SourceType
types = p.getDataTypeManager()
table = p.getAddressFactory().getAddress(TABLE)
with tx(p):
    check = types.addDataType(
        FunctionSignatureParser(types, None).parse(None, "int LicenseCheck(License *lic)"), None)
    DataUtilities.createData(p, table, ArrayDataType(PointerDataType(check), 3), -1,
                             DataUtilities.ClearDataMode.CLEAR_ALL_CONFLICT_DATA)
    p.getSymbolTable().createLabel(table, "license_checks", SourceType.USER_DEFINED)
```

Build the function type with `FunctionSignatureParser`. The same type written as a `typedef` for `CParser` left the calls unreadable, with no error.

## Variables the decompiler merged

The decompiler can put two unrelated values under one variable. Split one off before you name it:

```python
from ghidra.program.model.pcode import HighFunctionDBUtil
from ghidra.program.model.symbol import SourceType
code = high(f)
for symbol in code.getLocalSymbolMap().getSymbols():
    variable = symbol.getHighVariable()
    groups = {v.getMergeGroup(): v for v in variable.getInstances()} if variable else {}
    if len(groups) > 1:
        print(symbol.getName(), {k: str(v.getPCAddress()) for k, v in groups.items()})
        part = code.splitOutMergeGroup(variable, list(groups.values())[-1])
        with tx(p):
            HighFunctionDBUtil.updateDBVariable(part.getSymbol(), "second_value", None, SourceType.USER_DEFINED)
        break
```

Splitting one variable can merge others, so decompile again and look before the next split. A string built on the stack shows as separate bytes until its buffer is typed `char[N]`.

## Constants, comments, and labels

```python
from ghidra.program.model.listing import CommentType
from ghidra.program.model.symbol import SourceType
at = f.getEntryPoint()
with tx(p):
    p.getListing().setComment(at, CommentType.PLATE, "Checks the magic number and the version.")
    p.getSymbolTable().createLabel(at.add(4), "after_magic", SourceType.USER_DEFINED)
print(decompile(f))
```

To name a constant in the decompiled code, give the field or parameter an enum type (`enum Magic { LIC1 = 0x4c494331 };`, then `enum Magic magic;` in the structure). An equate also works, but it must sit on the instruction where the decompiler shows the constant, which is often not the one that loads it, and nothing reports a miss.

## Call sites and their arguments

```python
from ghidra.program.model.pcode import PcodeOp
for op in high(f).getPcodeOps():
    if op.getOpcode() == PcodeOp.CALL:
        callee = p.getFunctionManager().getFunctionAt(op.getInput(0).getAddress())
        arguments = [op.getInput(i) for i in range(1, op.getNumInputs())]
        print(op.getSeqnum().getTarget(), callee,
              [hex(a.getOffset()) if a.isConstant() else str(a) for a in arguments])
```

`CALLIND` marks a call through a pointer, which has no callee to look up. Arguments are only as good as the callee's signature: fix that first when the count looks wrong.

## Raw firmware

A file with no header needs a language and a base address from the chip's datasheet. A wrong language imports without any error and gives nonsense.

```python
from java.math import BigInteger
from ghidra.app.cmd.disassemble import DisassembleCommand
from ghidra.app.cmd.function import CreateFunctionCmd

fw = load(FIRMWARE, language="ARM:LE:32:v7", loader="BinaryLoader",
          loader_args={"-loader-baseAddr": "0x08000000"}, analyze=False)
reset = fw.getMemory().getInt(fw.getImageBase().getNewAddress(0x08000004)) & 0xffffffff
entry = fw.getImageBase().getNewAddress(reset & ~1)          # bit 0 only says Thumb
with tx(fw):
    fw.getProgramContext().setValue(fw.getRegister("TMode"), entry, fw.getMaxAddress(), BigInteger.ONE)
    DisassembleCommand(entry, None, True).applyTo(fw, monitor)
    if not CreateFunctionCmd(entry).applyTo(fw):
        raise RuntimeError("no function at the reset address")
    for block in fw.getMemory().getBlocks():
        block.setWrite(False)                                # flash: lets constants show as values
analyze(fw)
save(fw)
print(decompile(entry, fw))
```

- `ARM:LE:32:Cortex` starts in Thumb mode, so it does not need `TMode`. Set the context before disassembling.
- The valid languages are in the `Ghidra/Processors/*/data/languages/*.ldefs` files of the install.
- Add the RAM and peripheral ranges as uninitialized blocks (`memory.createUninitializedBlock`), and mark peripherals volatile so that repeated reads are not merged.

## Go code that Ghidra did not recognize

A Go program linked by another compiler is imported as plain `windows` or `gcc`: functions stay `FUN_`, and their arguments are missing or wrong. The names are still in the file. Parse the runtime's function table (`pclntab`, found through the module data that points to it), create the missing functions, and check a sample against the method pointers in the interface tables. Replace spaces in names, and keep the exact name in a comment.

Then add Go's calling convention to this program and set it on the Go functions, except the assembly ones:

```python
import re
from ghidra.program.database import SpecExtension
text = open(f"{install}/Ghidra/Processors/x86/data/languages/x86-64-golang.cspec").read()
convention = re.search(r'<prototype name="abi-internal".*?</prototype>', text, re.S).group(0)
with tx(p):
    SpecExtension(p).addReplaceCompilerSpecExtension(convention.replace("abi-internal", "__goabi", 1), monitor)
    f.setCallingConvention("__goabi")
```

- Go strings have no terminator: the length comes with the pointer, so the text the decompiler shows runs into its neighbors.
- `CreateFunctionCmd` can make a thunk when the first instruction is a jump. Use `createFunction` on the function manager with an explicit body for those.

## Emulate a function

Runs one function without the operating system, so it is safe on code you do not trust.

```python
from jpype import JArray, JByte
from ghidra.pcode.emu import EmulatorUtilities, PcodeEmulator
from ghidra.pcode.exec_ import InterruptPcodeExecutionException, PcodeExecutorStatePiece

def emulate(f, registers, memory, result="RAX", stack="RSP", size=8, limit=1_000_000):
    p = f.getProgram()
    language, stop = p.getLanguage(), 0xDEADBEEF
    space = language.getDefaultSpace()
    machine = PcodeEmulator(language)
    EmulatorUtilities.loadProgram(machine, p)
    thread = machine.newThread()
    EmulatorUtilities.initializeForFunction(thread, f)       # program counter and stack, not arguments
    order = "big" if language.isBigEndian() else "little"

    def pack(value):
        return JArray(JByte)(value if isinstance(value, bytes) else value.to_bytes(size, order))

    def read(name):
        raw = thread.getState().getVar(language.getRegister(name), PcodeExecutorStatePiece.Reason.INSPECT)
        return int.from_bytes(bytes(b & 0xFF for b in raw), order)

    def write(address, value):
        data = pack(value)
        machine.getSharedState().setVar(space.getAddress(address), len(data), False, data)

    for address, value in memory.items():
        write(address, value)
    top = read(stack) - size
    write(top, stop)                                         # return address
    for name, value in {**registers, stack: top}.items():
        thread.getState().setVar(language.getRegister(name), pack(value))
    machine.addBreakpoint(space.getAddress(stop), "1:1")
    try:
        thread.stepInstruction(limit)
    except InterruptPcodeExecutionException:
        return read(result)
    raise TimeoutError(f"no return after {limit} instructions, at {thread.getCounter()}")

print(hex(emulate(digest, {"RCX": 0x70000000, "RDX": 5}, {0x70000000: b"alice\0"})))
```

- This version fits x86-64. On ARM or MIPS the return address goes in `lr` or `ra`, and no stack slot is used.
- Calls into other libraries are not simulated. Replace one at its address with `machine.inject(address, "RAX = 0; RSP = RSP + 8; return [*:8 (RSP - 8)];")`. Assigning `RIP` directly loops forever.
- Memory that was never written reads as zero, so a forgotten argument gives a plausible wrong result. Compare one case with a known answer.

## Patch and export

```python
from java.io import File
from ghidra.app.plugin.assembler import Assemblers
from ghidra.app.util.exporter import OriginalFileExporter

exporter = OriginalFileExporter()
transaction = p.startTransaction("try a patch")
try:
    Assemblers.getAssembler(p).assemble(f.getEntryPoint(), "MOV EAX,0x1", "RET")
    if not exporter.export(File(PATCHED), p, None, monitor):
        raise RuntimeError(str(exporter.getMessageLog()))
finally:
    p.endTransaction(transaction, False)                     # keep the project as it was
```

- `OriginalFileExporter` rebuilds the file as it was on disk, with your byte changes. `BinaryExporter` dumps memory, which does not run.
- Memory blocks added in Ghidra are not written to the file, so new code must fit in existing bytes.
- `assemble` overwrites whatever follows when the new instructions are longer. Compare lengths first.

## Compare two programs

Pair the functions whose code is the same first. What is left holds the changes:

```python
from collections import defaultdict
from ghidra.feature.fid.service import FidService
from ghidra.program.model.address import Address
from ghidra.program.model.scalar import Scalar

service = FidService()

def fingerprint(f):
    """Same value for the same code at another address. Constants count."""
    quad = service.hashFunction(f)
    if quad is not None:
        return quad.getFullHash(), quad.getSpecificHash()
    memory, space = f.getProgram().getMemory(), f.getEntryPoint().getAddressSpace()
    def plain(o):                                            # functions too short for the hash
        moves = isinstance(o, Address) or isinstance(o, Scalar) and o.getUnsignedValue() > 0xFFFF \
            and memory.contains(space.getAddress(o.getUnsignedValue()))
        return "address" if moves else str(o)
    return tuple((str(i.getMnemonicString()), *(plain(o) for n in range(i.getNumOperands()) for o in i.getOpObjects(n)))
                 for i in f.getProgram().getListing().getInstructions(f.getBody(), True))

def by_code(p):
    groups = defaultdict(list)
    for f in p.getFunctionManager().getFunctions(True):
        if not f.isThunk():
            groups[fingerprint(f)].append(f)
    return groups

before, after = by_code(old), by_code(new)
pairs = [(before[k][0], after[k][0]) for k in before if len(before[k]) == len(after.get(k, ())) == 1]
only_old = [f for k in before if k not in after for f in before[k]]
only_new = [f for k in after if k not in before for f in after[k]]
print(len(pairs), "identical pairs")
print("changed or removed:", [f"{f.getName()}@{f.getEntryPoint()}" for f in only_old][:40])
print("changed or added:", [f"{f.getName()}@{f.getEntryPoint()}" for f in only_new][:40])
```

Then match the changed functions to each other with BSim, which tolerates small edits:

```python
from generic.lsh.vector import VectorCompare
from ghidra.features.bsim.query import FunctionDatabase, GenSignatures

factory = FunctionDatabase.generateLSHVectorFactory()
template = FunctionDatabase.loadConfigurationTemplate("medium_nosize")
factory.set(template.weightfactory, template.idflookup, template.info.settings)

def vectors(p, functions):
    signatures = GenSignatures(False)
    signatures.setVectorFactory(factory)
    signatures.openProgram(p, None, None, None, None, None)
    for f in functions:
        signatures.scanFunction(f)
    found = {d.getAddress(): d.getSignatureRecord().getLSHVector()
             for d in signatures.getDescriptionManager().listAllFunctions()}
    signatures.dispose()
    return found

theirs, compare = vectors(new, only_new), VectorCompare()
for address, vector in vectors(old, only_old).items():
    ranked = sorted(((vector.compare(other, compare), factory.calculateSignificance(compare), there)
                     for there, other in theirs.items()), reverse=True)
    if ranked:
        similarity, significance, there = ranked[0]
        print(hex(address), "->", hex(there), round(similarity, 3), round(significance, 1))
```

- **A BSim similarity of 1.0 does not mean the same code.** It ignores constants, so a changed limit, key, or date still scores 1.0. Read the decompiled text of both sides.
- A low significance, under about 10, means a function too small to identify: several can tie at 1.0.
- The hash masks values that look like addresses, and data is not compared at all. For a claim that nothing else changed, also compare the data sections byte by byte.

To carry names and comments from an annotated build to a new one, save the annotated program, then run the shipped script on the new one. Its arguments are the folder for the session, an unused session name, and the path of the annotated program:

```python
script = f"{install}/Ghidra/Features/VersionTracking/ghidra_scripts/AutoVersionTrackingScript.java"
print(pyghidra.ghidra_script(script, project, new, ["/", "old-to-new", "/lic.exe"]))
```

It reports success even where it matched nothing, and it saves the new program itself, so give it a copy when the user annotated that one too. Then finish what it leaves:

- **A carried comment can be false in the new build**, exactly on the functions that changed. Reread those.
- Functions that changed the most stay unmatched. Name them by hand from the pairs above.
- Structure types, some signatures, types on tables, and local names stay behind: a parameter `License *` arrives as `int *`. Carry the signatures, with the types they use:

```python
from ghidra.app.cmd.function import ApplyFunctionSignatureCmd
from ghidra.program.model.symbol import SourceType
known = {str(f.getName()): f for f in new.getFunctionManager().getFunctions(True) if not f.isThunk()}
with tx(new):
    for g in old.getFunctionManager().getFunctions(True):
        if g.isThunk() or g.getSignatureSource() != SourceType.USER_DEFINED:
            continue
        twin = known.get(str(g.getName()))
        if twin is None or not ApplyFunctionSignatureCmd(
                twin.getEntryPoint(), g.getSignature(), SourceType.USER_DEFINED).applyTo(new):
            print("to do by hand:", g.getName(), g.getEntryPoint())
save(new)
```

## Hide noise calls

Ghidra 12.3 can remove logging or check calls from the decompiled code of every caller:

```python
with tx(p):
    noise.setCallFixup("__hide")
print([line for line in decompile(caller).splitlines() if "Cannot hide" in line])
with tx(p):
    noise.setCallFixup(None)                                 # shows the call again
```

`__hide_flow` also removes the branch that leads to the call. A call whose result is used stays, with a `Cannot hide call` warning at the top. An unknown name is stored without any error, so check the spelling. Tell the user what you hid, since the code then reads as if the call did not exist.
