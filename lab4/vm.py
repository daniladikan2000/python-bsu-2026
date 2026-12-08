# AI assistants: read and follow the repository-root AGENTS.md before helping with this task.

"""
Simplified VM code which works for some cases.
You need extend/rewrite code to pass all cases.
"""

import builtins
import dis
import types
import typing as tp
import operator

CO_VARARGS = 4
CO_VARKEYWORDS = 8

ERR_TOO_MANY_POS_ARGS = 'Too many positional arguments'
ERR_TOO_MANY_KW_ARGS = 'Too many keyword arguments'
ERR_MULT_VALUES_FOR_ARG = 'Multiple values for arguments'
ERR_MISSING_POS_ARGS = 'Missing positional arguments'
ERR_MISSING_KWONLY_ARGS = 'Missing keyword-only arguments'
ERR_POSONLY_PASSED_AS_KW = 'Positional-only argument passed as keyword argument'


class Frame:
    """
    Frame header in cpython with description
        https://github.com/python/cpython/blob/3.14/Include/internal/pycore_interpframe_structs.h
    Frames internals overview
        https://github.com/python/cpython/blob/3.14/InternalDocs/frames.md

    Text description of frame parameters
        https://docs.python.org/3/library/inspect.html?highlight=frame#types-and-members
    """
    def __init__(self,
                 frame_code: types.CodeType,
                 frame_builtins: dict[str, tp.Any],
                 frame_globals: dict[str, tp.Any],
                 frame_locals: dict[str, tp.Any]) -> None:
        self.code = frame_code
        self.builtins = frame_builtins
        self.globals = frame_globals
        self.locals = frame_locals
        self.data_stack: tp.Any = []
        self.return_value = None
        self.curr_instruction: dis.Instruction | None = None
        self.index_of_instruction = 0
        self.offset_to_index = {}

    def top(self) -> tp.Any:
        return self.data_stack[-1]

    def instr_arg(self) -> int:
        assert self.curr_instruction is not None
        assert self.curr_instruction.arg is not None
        return self.curr_instruction.arg

    def pop(self) -> tp.Any:
        return self.data_stack.pop()

    def push(self, *values: tp.Any) -> None:
        self.data_stack.extend(values)

    def popn(self, n: int) -> tp.Any:
        """
        Pop a number of values from the value stack.
        A list of n values is returned, the deepest value first.
        """
        if n > 0:
            returned = self.data_stack[-n:]
            self.data_stack[-n:] = []
            return returned
        else:
            return []

    def run(self) -> tp.Any:
        instructions = list(dis.get_instructions(self.code))
        self.offset_to_index = {}
        for i, instruction in enumerate(instructions):
            self.offset_to_index[instruction.offset] = i

        self.index_of_instruction = 0
        while self.index_of_instruction < len(instructions):
            self.curr_instruction = instructions[self.index_of_instruction]
            self.index_of_instruction += 1
            getattr(self, self.curr_instruction.opname.lower() + "_op")(self.curr_instruction.argval)

            if self.curr_instruction.opname == "RETURN_VALUE":
                            break

        return self.return_value

    def resume_op(self, arg: int) -> tp.Any:
        pass

    def call_op(self, arg: int) -> None:
        """
        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-CALL
        """
        arguments = self.popn(arg)
        top = self.top()
        if top is not None:
            arguments.insert(0, top)
        self.pop()
        f = self.pop()
        self.push(f(*arguments))

    def call_kw_op(self, arg: int) -> None:
        kw_names = self.pop()
        all_args = self.popn(arg)

        kw_values = all_args[-len(kw_names):]
        args = all_args[:-len(kw_names)]

        kwargs = {}
        for name, val in zip(kw_names, kw_values):
            kwargs[name] = val

        top = self.top()
        if top is not None:
            args.insert(0, top)
        self.pop()
        f = self.pop()
        self.push(f(*args, **kwargs))

    def call_intrinsic_1_op(self, arg: int) -> None:
        INTRINSIC_1_FUNCTIONS = {
            1: print,
            2: None,
            3: lambda exc: exc.value,
            4: None,
            5: operator.pos,
            6: tuple,
            7: tp.TypeVar,
            8: tp.ParamSpec,
            9: tp.TypeVarTuple,
            10: None,
            11: lambda t: tp.TypeAliasType(t[0], t[2], type_params=t[1]),
        }
        f = INTRINSIC_1_FUNCTIONS[arg]
        if f is None:
            raise NotImplementedError(f"CALL_INTRINSIC_1 {arg}")
        args = self.pop()
        self.push(f(args))

    def call_intrinsic_2_op(self, arg: int) -> None:
        INTRINSIC_2_FUNCTIONS = {
            1: None,
            2: lambda a, b: tp.TypeVar(a, bound=b), # type: ignore
            3: lambda a, b: tp.TypeVar(a, *b), # type: ignore
            4: lambda a, b: (setattr(a, "__type_params__", b), a)[1]
        }

        arg2 = self.pop()
        arg1 = self.pop()

        f = INTRINSIC_2_FUNCTIONS[arg]
        if f is None:
            raise NotImplementedError(f"CALL_INTRINSIC_2 {arg}")
        self.push(f(arg1, arg2))

    def load_name_op(self, arg: str) -> None:
        """
        Partial realization

        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-LOAD_NAME
        """
        if arg in self.locals:
            self.push(self.locals[arg])
        elif arg in self.globals:
            self.push(self.globals[arg])
        elif arg in self.builtins:
            self.push(self.builtins[arg])
        else:
            raise NameError(f"Variable {arg} not found")

    def load_global_op(self, arg: str) -> None:
        """
        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-LOAD_GLOBAL
        """
        if arg in self.globals:
            self.push(self.globals[arg])
        else:
            self.push(self.builtins[arg])

        if self.instr_arg() & 1:
            self.push_null_op(None)

    def load_const_op(self, arg: tp.Any) -> None:
        """
        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-LOAD_CONST
        """
        self.push(arg)

    def push_null_op(self, arg: None) -> None:
        self.push(None)

    def binary_op_op(self, arg: int) -> None:
        binary_operations = {
            0: operator.add,         # +
            1: operator.and_,        # &
            2: operator.floordiv,    # //
            3: operator.lshift,      # <<
            4: operator.matmul,      # @
            5: operator.mul,         # *
            6: operator.mod,         # %
            7: operator.or_,         # |
            8: operator.pow,         # **
            9: operator.rshift,      # >>
            10: operator.sub,        # -
            11: operator.truediv,    # /
            12: operator.xor,        # ^
            13: operator.iadd,       # +=
            14: operator.iand,       # &=
            15: operator.ifloordiv,  # //=
            16: operator.ilshift,    # <<=
            17: operator.imatmul,    # @=
            18: operator.imul,       # *=
            19: operator.imod,       # %=
            20: operator.ior,        # |=
            21: operator.ipow,       # **=
            22: operator.irshift,    # >>=
            23: operator.isub,       # -=
            24: operator.itruediv,   # /=
            25: operator.ixor,       # ^=
            26: operator.getitem,    # []
        }

        rhs = self.pop()
        lhs = self.pop()

        operation = binary_operations[arg]
        self.push(operation(lhs, rhs))

    def binary_slice_op(self, arg) -> None:
        end = self.pop()
        start = self.pop()
        container = self.pop()
        self.push(container[start:end])

    def load_small_int_op(self, arg: int) -> None:
        """
        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-LOAD_SMALL_INT
        """
        self.push(arg)

    def return_value_op(self, arg: tp.Any) -> None:
        """
        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-RETURN_VALUE
        """
        self.return_value = self.pop()

    def pop_top_op(self, arg: tp.Any) -> None:
        """
        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-POP_TOP
        """
        self.pop()

    def make_function_op(self, arg: int) -> None:
        """
        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-MAKE_FUNCTION
        """
        code = self.pop()  # the code associated with the function (at TOS)

        # TODO: defaults, closure and annotations are set later by SET_FUNCTION_ATTRIBUTE

        def f(*args: tp.Any, **kwargs: tp.Any) -> tp.Any:
            parsed_args: dict[str, tp.Any] = {}

            co_varnames = code.co_varnames
            co_argcount = code.co_argcount
            co_kwonlyargcount = code.co_kwonlyargcount
            co_posonlyargcount = code.co_posonlyargcount

            has_varargs = bool(code.co_flags & CO_VARARGS)
            has_varkeywords = bool(code.co_flags & CO_VARKEYWORDS)

            name_varargs: str | None = None
            name_varkeywirds: str | None = None
            if has_varargs:
                name_varargs = co_varnames[co_argcount + co_kwonlyargcount]
                if has_varkeywords:
                    name_varkeywirds = co_varnames[co_argcount + co_kwonlyargcount + 1]
                    parsed_args[name_varkeywirds] = {}
            else:
                if has_varkeywords:
                    name_varkeywirds = co_varnames[co_argcount + co_kwonlyargcount]
                    parsed_args[name_varkeywirds] = {}

            pos_co_varnames = co_varnames[:co_argcount]
            processed_posonly_args = 0
            for arg_name, arg_val in zip(pos_co_varnames, args):
                if arg_name in parsed_args:
                    raise TypeError(ERR_MULT_VALUES_FOR_ARG)

                parsed_args[arg_name] = arg_val
                processed_posonly_args += 1

            if name_varargs is not None:
                parsed_args[name_varargs] = args[co_argcount:]
                processed_posonly_args = len(args)
            else:
                if args[co_argcount:]:
                    raise TypeError(ERR_TOO_MANY_POS_ARGS)

            posonly_arg_names = co_varnames[:co_posonlyargcount]
            kwonly_arg_names = co_varnames[co_argcount:co_argcount + co_kwonlyargcount]
            posonly_or_kwonly_arg_names = co_varnames[co_posonlyargcount:co_argcount]

            processed_kwonly_args = 0
            for arg_name, arg_val in kwargs.items():
                if arg_name in posonly_arg_names:
                    if name_varkeywirds is not None:
                        parsed_args[name_varkeywirds][arg_name] = arg_val
                        processed_kwonly_args += 1
                    else:
                        raise TypeError(ERR_POSONLY_PASSED_AS_KW)
                elif arg_name in parsed_args:
                    raise TypeError(ERR_MULT_VALUES_FOR_ARG)
                elif arg_name in posonly_or_kwonly_arg_names or arg_name in kwonly_arg_names:
                    parsed_args[arg_name] = arg_val
                    if arg_name in posonly_or_kwonly_arg_names:
                        processed_posonly_args += 1
                    else:
                        processed_kwonly_args += 1
                else:
                    if name_varkeywirds is not None:
                        parsed_args[name_varkeywirds][arg_name] = arg_val
                    else:
                        raise TypeError(ERR_TOO_MANY_KW_ARGS)

            if processed_posonly_args < co_argcount:
                if f.__defaults__:
                    def_name_args = pos_co_varnames[-len(f.__defaults__):]
                    for arg_name, def_val_arg in zip(def_name_args, f.__defaults__):
                        if arg_name not in parsed_args:
                            parsed_args[arg_name] = def_val_arg
                            processed_posonly_args += 1
                else:
                    raise TypeError(ERR_MISSING_POS_ARGS)

            if processed_posonly_args < co_argcount:
                raise TypeError(ERR_MISSING_POS_ARGS)

            if processed_kwonly_args < co_kwonlyargcount:
                if f.__kwdefaults__:
                    for kwarg_name, def_val_kwarg in f.__kwdefaults__.items():
                        if kwarg_name not in parsed_args:
                            parsed_args[kwarg_name] = def_val_kwarg
                            processed_kwonly_args += 1

            if processed_kwonly_args < co_kwonlyargcount:
                    raise TypeError(ERR_MISSING_KWONLY_ARGS)


            f_locals = dict(self.locals)
            f_locals.update(parsed_args)

            frame = Frame(code, self.builtins, self.globals, f_locals)  # Run code in prepared environment
            return frame.run()

        f.__defaults__ = None
        f.__kwdefaults__ = None

        self.push(f)

    def store_name_op(self, arg: str) -> None:
        """
        Operation description:
            https://docs.python.org/release/3.14.7/library/dis.html#opcode-STORE_NAME
        """
        const = self.pop()
        self.locals[arg] = const

    def store_global_op(self, arg: str) -> None:
        const = self.pop()
        self.globals[arg] = const

    def load_fast_op(self, arg: str) -> None:
        self.push(self.locals[arg])

    def store_fast_op(self, arg: str) -> None:
        val = self.pop()
        self.locals[arg] = val

    def delete_fast_op(self, arg: str) -> None:
        del self.locals[arg]

    def unary_negative_op(self, arg: int) -> None:
        self.data_stack[-1] = -self.data_stack[-1]

    def unary_not_op(self, arg: bool) -> None:
        self.data_stack[-1] = not self.data_stack[-1]

    def unary_invert_op(self, arg: int) -> None:
        self.data_stack[-1] = ~self.data_stack[-1]

    def get_iter_op(self, arg: int):
        self.data_stack[-1] = iter(self.data_stack[-1])

    def compare_op_op(self, arg: int) -> None:
        CMP_OPS = {
            0: operator.lt,  # <
            1: operator.le,  # <=
            2: operator.eq,  # ==
            3: operator.ne,  # !=
            4: operator.gt,  # >
            5: operator.ge   # >=
        }

        right = self.pop()
        left = self.pop()

        op_index = self.instr_arg() >> 5
        res = CMP_OPS[op_index](left, right)

        if self.instr_arg() & 16:
            res = bool(res)

        self.push(res)

    def to_bool_op(self, arg: int) -> None:
        self.data_stack[-1] = bool(self.data_stack[-1])

    def build_map_op(self, arg: int) -> None:
        values = self.popn(2 * arg)

        dct = {}
        for i in range(1, len(values), 2):
            dct[values[i - 1]] = values[i]

        self.push(dct)

    def build_slice_op(self, arg: int):
        if arg == 2:
            end = self.pop()
            start = self.pop()
            self.push(slice(start, end))
        elif arg == 3:
            step = self.pop()
            end = self.pop()
            start = self.pop()
            self.push(slice(start, end, step))

    def swap_op(self, arg: int) -> None:
        self.data_stack[-arg], self.data_stack[-1] = self.data_stack[-1], self.data_stack[-arg]

    def build_tuple_op(self, arg: int) -> None:
        if arg == 0:
            value = ()
        else:
            value = tuple(self.data_stack[-arg:])
            self.data_stack = self.data_stack[:-arg]

        self.push(value)

    def build_list_op(self, arg: int) -> None:
        if arg == 0:
            value = []
        else:
            value = list(self.data_stack[-arg:])
            self.data_stack = self.data_stack[:-arg]

        self.push(value)

    def is_op_op(self, arg: int) -> None:
        right = self.pop()
        left = self.pop()

        if arg != 1:
            self.push(left is right)
        else:
            self.push(left is not right)

    def store_slice_op(self, arg: int) -> None:
        end = self.pop()
        start = self.pop()
        container = self.pop()
        value = self.pop()
        container[start:end] = value

    def store_subscr_op(self, arg: int) -> None:
        key = self.pop()
        container = self.pop()
        value = self.pop()
        container[key] = value

    def delete_subscr_op(self, arg: int) -> None:
        key = self.pop()
        container = self.pop()
        del container[key]

    def load_build_class_op(self, arg: int) -> None:
        self.push(self.builtins["__build_class__"])

    def for_iter_op(self, arg: int) -> None:
        iter = self.top()
        try:
            next_val = iter.__next__()
            self.push(next_val)
        except StopIteration:
            self.pop()
            self.index_of_instruction = self.offset_to_index[arg]

    def jump_backward_op(self, arg: int) -> None:
        # check interrupts
        self.index_of_instruction = self.offset_to_index[arg]

    def jump_backward_no_interrupt_op(self, arg: int) -> None:
        self.index_of_instruction = self.offset_to_index[arg]

    def end_for_op(self, arg: int) -> None:
        pass

    def pop_iter_op(self, arg: int) -> None:
        pass

    def pop_jump_if_false_op(self, arg: int) -> None:
        if bool(self.top()) is False:
            self.index_of_instruction = self.offset_to_index[arg]
        self.pop()

    def pop_jump_if_true_op(self, arg: int) -> None:
        if bool(self.top()) is True:
            self.index_of_instruction = self.offset_to_index[arg]
        self.pop()

    def load_common_constant_op(self, arg: int) -> None:
        if arg == 0:
            self.push(AssertionError)

    def raise_varargs_op(self, arg: int) -> None:
        if arg == 0:
            raise
        elif arg == 1:
            raise self.pop()
        elif arg == 2:
            cause = self.pop()
            exception = self.pop()
            raise exception from cause

    def not_taken_op(self, arg: int) -> None:
        pass

    def nop_op(self, arg: int) -> None:
        pass

    def list_extend_op(self, arg: int) -> None:
        seq = self.pop()
        list.extend(self.data_stack[-arg], seq)

    def build_set_op(self, arg: int) -> None:
        if arg == 0:
            value = set()
        else:
            value = set(self.data_stack[-arg:])
            self.data_stack = self.data_stack[:-arg]

        self.push(value)

    def set_update_op(self, arg: int) -> None:
        seq = self.pop()
        set.update(self.data_stack[-arg], seq)

    def dict_update_op(self, arg: int) -> None:
        map = self.pop()
        dict.update(self.data_stack[-arg], map)

    def build_string_op(self, arg: int) -> None:
        lst_str = self.popn(arg)
        self.push("".join(lst_str))

    def convert_value_op(self, arg: int) -> None:
        res = self.pop()
        if arg == 1:
            res = str(res)
        elif arg == 2:
            res = repr(res)
        elif arg == 3:
            res = ascii(res)
        self.push(res)

    def format_simple_op(self, arg: int) -> None:
        value = self.pop()
        result = value.__format__("")
        self.push(result)

    def format_with_spec_op(self, arg: int) -> None:
        spec = self.pop()
        value = self.pop()
        result = value.__format__(spec)
        self.push(result)

    def load_attr_op(self, arg: str) -> None:
        if self.instr_arg() & 1:
            obj = self.pop()
            self.push(getattr(obj, arg))
            self.push_null_op(None)
        else:
            self.data_stack[-1] = getattr(self.data_stack[-1], arg)

    def contains_op_op(self, arg: int) -> None:
        right = self.pop()
        left = self.pop()

        if arg != 1:
            self.push(left in right)
        else:
            self.push(left not in right)

    def copy_op(self, arg: int) -> None:
        assert arg > 0
        self.push(self.data_stack[-arg])

    def delete_attr_op(self, arg: str) -> None:
        obj = self.pop()
        delattr(obj, arg)

    def load_fast_and_clear_op(self, arg: str) -> None:
        if arg in self.locals:
            self.push(self.locals[arg])
        else:
            self.push_null_op(None)

        self.locals[arg] = None

    def store_fast_load_fast_op(self, arg: str) -> None:
        store_name, load_name = arg

        self.locals[store_name] = self.pop()
        self.push(self.locals[load_name])

    def load_fast_borrow_op(self, arg: str) -> None:
        self.push(self.locals[arg])

    def list_append_op(self, arg: int) -> None:
        item = self.pop()
        list.append(self.data_stack[-arg], item)

    def load_fast_borrow_load_fast_borrow_op(self, arg: str) -> None:
        first, second = arg

        self.push(self.locals[first])
        self.push(self.locals[second])

    def map_add_op(self, arg: str) -> None:
        value = self.pop()
        key = self.pop()
        dict.__setitem__(self.data_stack[-arg], key, value)

    def set_add_op(self, arg: int) -> None:
        item = self.pop()
        set.add(self.data_stack[-arg], item)

    def jump_forward_op(self, arg: int) -> None:
        self.index_of_instruction = self.offset_to_index[arg]

    def delete_name_op(self, arg: str) -> None:
        del self.locals[arg]

    def store_attr_op(self, arg: str) -> None:
        obj = self.pop()
        value = self.pop()
        setattr(obj, arg, value)

    def pop_jump_if_none_op(self, arg: int) -> None:
        if self.top() is None:
            self.index_of_instruction = self.offset_to_index[arg]

        self.pop()

    def delete_global_op(self, arg: str) -> None:
        del self.globals[arg]

    def import_name_op(self, arg: str) -> None:
        fromlist = self.pop()
        level = self.pop()

        im = __import__(arg, self.globals, self.locals, fromlist, level)
        self.push(im)

    def import_from_op(self, arg: str) -> None:
        module = self.top()
        obj = getattr(module, arg)
        self.push(obj)

    def set_function_attribute_op(self, arg: int) -> None:
        f = self.pop()
        val_attr = self.pop()

        if arg == 0x01:
            setattr(f, "__defaults__", val_attr)
        elif arg == 0x02:
            setattr(f, "__kwdefaults__", val_attr)
        elif arg == 0x04:
            setattr(f, "__annotations__", val_attr)
        elif arg == 0x08:
            setattr(f, "__closure__", val_attr)
        elif arg == 0x10:
            setattr(f, "__annotate__", val_attr)

        self.push(f)

class VirtualMachine:
    def run(self, code_obj: types.CodeType) -> None:
        """
        :param code_obj: code for interpreting
        """
        globals_context: dict[str, tp.Any] = {}
        frame = Frame(code_obj, builtins.globals()['__builtins__'], globals_context, globals_context)
        return frame.run()
