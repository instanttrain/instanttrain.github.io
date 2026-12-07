import math  # Imports Python's math module so we can use math.sqrt() for square roots.
import re  # Imports Python's regular-expression module to convert math shorthand into explicit Python.
import tkinter as tk  # Imports tkinter, which creates windows, buttons, and text boxes in Python.
import tkinter.font as tkfont  # Imports font helpers so we can control font family, size, and bold weight.

# Shared typography, dimension, and color constants accessible anywhere in this script.
fontCalc = "Consolas"
fontSizeContext = 18
fontSizeDisplay = 36
fontSizeButton = 20

buttonSize = 70

colorBGMain = "#A8A8A8"
colorBorderLight = "#FFFFFF"
colorBorderDark = "#333333"
colorTextDark = "#000000"
colorButtonModifier = "#6DA8DE"
colorButtonNumber = "#D9D29E"
colorButtonEquals = "#B86B43"
colorBGContext1 = "#345E6A"
colorBGContext2 = "#294E58"
colorBGDisplay1 = "#3A4C69"
colorBGDisplay2 = "#2C3B52"


class PythonCalculator:
    def __init__(self, window: tk.Tk):  # sets inital state when PythonCalculator is created
        # To clarify some of the confusing syntax in here: Each container has its own grid. Child containers sit inside a cell of their parent grid as well.
        # The context box, display box, and buttons are all in their own shared column so they're oriented correctly vertically.
        # There's also an inner grid of buttons that ensures their columns and rows are oriented as well: keypadFrame. It's a four-column grid that lives inside column 0 of mainFrame, which lives inside column 0 of window.

        # "self" refers to this specific calculator instance so its settings stay attached to it.
        self.window = window
        self.window.title("PythonCalculator")

        # Set starting window dimensions.
        self.baseWidth = 520
        self.baseHeight = 760
        self.baseButtonFontSize = fontSizeButton
        self.aspectRatio = self.baseWidth / self.baseHeight

        # Internal state flags and lists for resizing and tracking evaluation state.
        self.resizing = False
        self.lastSize = (self.baseWidth, self.baseHeight)
        self.justEvaluated = False
        self.isRepeatingResult = False
        self.lastAnswer = ""
        self.contextText = "Ready."
        self.displayText = ""
        self.helpVisible = False
        self.helpOverlay: tk.Toplevel | None = None
        self.buttonFonts: list[tkfont.Font] = []
        self.buttonFrames: list[tk.Frame] = []

        self.contextFont = tkfont.Font(family=fontCalc, size=fontSizeContext)
        self.displayFont = tkfont.Font(family=fontCalc, size=fontSizeDisplay)
        self.helpFont = tkfont.Font(family=fontCalc, size=fontSizeContext)

        self.window.geometry(f"{self.baseWidth}x{self.baseHeight}")
        self.window.resizable(True, True)
        self.window.configure(bg=colorBGMain)  # set window background color.
        self.window.columnconfigure(0, weight=1)  # "Column 0 should expand to fill horizontal space."
        self.window.rowconfigure(0, weight=1)  # Row 0 should expand to fill vertical space."

        # Configure mainFrame rows: row 0 = context box, row 1 = display box, row 2 = keypad grid.
        # Top and bottom padding here (40px) matches the outer margin so top and bottom gaps match.
        self.mainFrame = tk.Frame(self.window, bg=colorBGMain)
        self.mainFrame.grid(row=0, column=0, padx=16, pady=40, sticky="nsew")  # This stretches with the window because the row and column weight was set to 1 earlier.
        self.mainFrame.columnconfigure(0, weight=1)
        self.mainFrame.rowconfigure(0, weight=0)
        self.mainFrame.rowconfigure(1, weight=0)
        self.mainFrame.rowconfigure(2, weight=1)

        self.contextBorder, self.contextCanvas = self._create_display_box(
            rowIdx=0,
            onConfigure=self._render_context_box,
        )
        self.displayBorder, self.displayCanvas = self._create_display_box(
            rowIdx=1,
            onConfigure=self._render_display_box,
        )

        # keypadFrame holds all calculator buttons centered horizontally in column 0.
        self.keypadFrame = tk.Frame(self.mainFrame, bg=colorBGMain)
        self.keypadFrame.grid(row=2, column=0, sticky="n")

        for col in range(4):
            self.keypadFrame.columnconfigure(col, weight=0)

        for row in range(6):
            self.keypadFrame.rowconfigure(row, weight=0)

        buttonSpecs = [
            # Row 0 (highest row): Help ("?"), Answer ("ANS"), Percentage ("%"), Clear ("C").
            ("?", 0, 0, colorButtonEquals, colorBorderLight, self._show_help),
            ("ANS", 0, 1, colorButtonModifier, colorBorderLight, self._insert_answer),
            ("%", 0, 2, colorButtonModifier, colorBorderLight, self._append_text),
            ("C", 0, 3, colorButtonModifier, colorBorderLight, self._clear_calculator),
            # Row 1: Square root ("√"), Exponent ("E" -> displays "^"), Left "(", Right ")".
            ("√", 1, 0, colorButtonModifier, colorBorderLight, self._append_text),
            ("E", 1, 1, colorButtonModifier, colorBorderLight, self._append_text),
            ("(", 1, 2, colorButtonModifier, colorBorderLight, self._append_text),
            (")", 1, 3, colorButtonModifier, colorBorderLight, self._append_text),
            # Rows 2..4 hold the standard digit rows (7-9, 4-6, 1-3) and operators in column 3.
            ("7", 2, 0, colorButtonNumber, colorTextDark, self._append_text),
            ("8", 2, 1, colorButtonNumber, colorTextDark, self._append_text),
            ("9", 2, 2, colorButtonNumber, colorTextDark, self._append_text),
            ("/", 2, 3, colorButtonModifier, colorBorderLight, self._append_text),
            ("4", 3, 0, colorButtonNumber, colorTextDark, self._append_text),
            ("5", 3, 1, colorButtonNumber, colorTextDark, self._append_text),
            ("6", 3, 2, colorButtonNumber, colorTextDark, self._append_text),
            ("X", 3, 3, colorButtonModifier, colorBorderLight, self._append_text),
            ("1", 4, 0, colorButtonNumber, colorTextDark, self._append_text),
            ("2", 4, 1, colorButtonNumber, colorTextDark, self._append_text),
            ("3", 4, 2, colorButtonNumber, colorTextDark, self._append_text),
            ("-", 4, 3, colorButtonModifier, colorBorderLight, self._append_text),
            # Row 5 holds "0", decimal point ".", evaluation "=", and addition "+".
            ("0", 5, 0, colorButtonNumber, colorTextDark, self._append_text),
            (".", 5, 1, colorButtonNumber, colorTextDark, self._append_text),
            ("=", 5, 2, colorButtonEquals, colorBorderLight, self._evaluate_expression),
            ("+", 5, 3, colorButtonModifier, colorBorderLight, self._append_text),
        ]

        noArgLabels = {"?", "ANS", "C", "="}
        for label, rowIdx, colIdx, bg, fg, handler in buttonSpecs:
            cmd = handler if label in noArgLabels else (lambda val=label, fn=handler: fn(val))
            self._create_button(
                label,
                rowIdx,
                colIdx,
                bg=bg,
                fg=fg,
                command=cmd,
            )

        # Apply initial sizes, flush layout geometry, render initial gradients/text, and bind events.
        self._update_display_sizes(self.baseWidth)
        self._update_button_sizes(self.baseWidth, self.baseHeight)
        self.window.update_idletasks()
        self._render_context_box()
        self._render_display_box()
        self._bind_keyboard_shortcuts()
        self.window.bind("<Configure>", self._enforce_aspect_ratio)

        # DEBUG: Remove before release.
        self._bind_debug_shortcuts()

    # DEBUG: Remove before release.
    def _bind_debug_shortcuts(self) -> None:
        # Lets you press Escape during development to close the window quickly.
        self.window.bind("<Escape>", lambda _event: self.window.destroy())

    def _bind_keyboard_shortcuts(self) -> None:
        # Binds number keys, operators, parentheses, decimal point, Clear, Help, and Return to actions.
        for digit in "0123456789":
            self.window.bind(digit, lambda _event, val=digit: self._append_text(val))

        self.window.bind("<Return>", lambda _event: self._evaluate_expression())
        self.window.bind("c", lambda _event: self._clear_calculator())
        self.window.bind("C", lambda _event: self._clear_calculator())
        self.window.bind("h", lambda _event: self._show_help())
        self.window.bind("H", lambda _event: self._show_help())
        self.window.bind("?", lambda _event: self._show_help())
        self.window.bind("%", lambda _event: self._append_text("%"))
        self.window.bind("+", lambda _event: self._append_text("+"))
        self.window.bind("-", lambda _event: self._append_text("-"))
        self.window.bind("*", lambda _event: self._append_text("X"))
        self.window.bind("/", lambda _event: self._append_text("/"))
        self.window.bind("(", lambda _event: self._append_text("("))
        self.window.bind(")", lambda _event: self._append_text(")"))
        self.window.bind(".", lambda _event: self._append_text("."))

    def _create_display_box(self, rowIdx: int, onConfigure) -> tuple[tk.Frame, tk.Canvas]:
        # Creates a 2px white border frame and an inner canvas that redraws on resize.
        borderFrame = tk.Frame(
            self.mainFrame,
            bg=colorBorderLight,
            padx=2,
            pady=2,
        )
        borderFrame.grid(
            row=rowIdx,
            column=0,
            padx=14,
            pady=(0, 18),
            sticky="ew",
        )
        borderFrame.grid_propagate(False)

        canvas = tk.Canvas(
            borderFrame,
            width=1,
            height=1,
            bd=0,
            highlightthickness=0,
            relief="flat",
        )
        canvas.pack(fill="both", expand=True)
        canvas.bind("<Configure>", lambda _event: onConfigure())
        return borderFrame, canvas

    def _create_button(
        self,
        label: str,
        rowIdx: int,
        colIdx: int,
        bg: str,
        command,
        fg: str = colorTextDark,
    ) -> tk.Button:
        # Creates a dark border frame around a button so each button has a crisp 2px outline.
        leftPad = 0 if colIdx == 0 else 6
        rightPad = 0 if colIdx == 3 else 6
        topPad = 0 if rowIdx == 0 else 6
        bottomPad = 0 if rowIdx == 5 else 6

        borderFrame = tk.Frame(
            self.keypadFrame,
            bg=colorBorderDark,
            padx=2,
            pady=2,
        )
        borderFrame.grid(
            row=rowIdx,
            column=colIdx,
            padx=(leftPad, rightPad),
            pady=(topPad, bottomPad),
            sticky="",
        )
        # Disabling propagation keeps borderFrame at our exact square pixel dimensions.
        borderFrame.grid_propagate(False)
        borderFrame.pack_propagate(False)
        self.buttonFrames.append(borderFrame)

        btnFont = tkfont.Font(
            family=fontCalc,
            size=self.baseButtonFontSize,
            weight="bold",
        )
        self.buttonFonts.append(btnFont)

        btn = tk.Button(
            borderFrame,
            text=label,
            fg=fg,
            bg=bg,
            bd=0,
            padx=0,
            pady=0,
            relief="flat",
            highlightthickness=0,
            font=btnFont,
            command=command,
        )
        btn.pack(fill="both", expand=True)
        return btn

    def _draw_vertical_gradient(
        self,
        canvas: tk.Canvas,
        width: int,
        height: int,
        topHex: str,
        bottomHex: str,
    ) -> None:
        # Draws horizontal scanline bars from topHex at the top to bottomHex at the bottom.
        canvas.delete("gradient")
        if width <= 0 or height <= 0:
            return

        topRgb = (
            int(topHex[1:3], 16),
            int(topHex[3:5], 16),
            int(topHex[5:7], 16),
        )
        bottomRgb = (
            int(bottomHex[1:3], 16),
            int(bottomHex[3:5], 16),
            int(bottomHex[5:7], 16),
        )

        steps = max(1, height)
        for y in range(height):
            ratio = y / (steps - 1) if steps > 1 else 0.0
            r = round(topRgb[0] + (bottomRgb[0] - topRgb[0]) * ratio)
            g = round(topRgb[1] + (bottomRgb[1] - topRgb[1]) * ratio)
            b = round(topRgb[2] + (bottomRgb[2] - topRgb[2]) * ratio)
            color = f"#{r:02X}{g:02X}{b:02X}"
            canvas.create_line(0, y, width, y, fill=color, tags="gradient")

    def _has_repeating_decimal(self, text: str) -> bool:
        # Detects repeating decimal tails in a decimal string representation.
        if "." not in text or "e" in text.lower():
            return False
        _, frac = text.split(".", 1)
        if len(frac) < 6:
            return False
        # Check for repeating digit cycles (length 1..4) near the fractional tail.
        for period in range(1, 5):
            if len(frac) >= period * 3:
                chunk = frac[-period:]
                if frac.endswith(chunk * 3):
                    return True
        return False

    def _format_display_value(self, availableWidth: int) -> tuple[str, str]:
        # Returns (renderedText, anchor). For repeating/overflowing results, keeps front + "..." on the left.
        raw = self.displayText
        if not raw:
            return "", "e"

        if self.isRepeatingResult or self._has_repeating_decimal(raw):
            if self.displayFont.measure(raw) <= availableWidth:
                return raw, "e"
            candidate = raw
            while len(candidate) > 1 and self.displayFont.measure(f"{candidate}...") > availableWidth:
                candidate = candidate[:-1]
            return f"{candidate}...", "w"

        if self.displayFont.measure(raw) > availableWidth:
            # Show the rightmost portion when a non-repeating value exceeds the display width.
            return raw, "e"

        return raw, "e"

    def _render_context_box(self) -> None:
        # Renders the blue-green vertical gradient and left-aligned white text inside the context box.
        width = max(1, self.contextCanvas.winfo_width())
        height = max(1, self.contextCanvas.winfo_height())
        self._draw_vertical_gradient(self.contextCanvas, width, height, colorBGContext1, colorBGContext2)
        self.contextCanvas.delete("content")
        self.contextCanvas.create_text(
            16,
            height // 2,
            text=self.contextText,
            fill=colorBorderLight,
            font=self.contextFont,
            anchor="w",
            tags="content",
        )

    def _render_display_box(self) -> None:
        # Renders the blue vertical gradient and white text inside the display box.
        width = max(1, self.displayCanvas.winfo_width())
        height = max(1, self.displayCanvas.winfo_height())
        self._draw_vertical_gradient(self.displayCanvas, width, height, colorBGDisplay1, colorBGDisplay2)
        self.displayCanvas.delete("content")

        availableWidth = max(1, width - 32)
        renderedText, anchor = self._format_display_value(availableWidth)
        xPos = 16 if anchor == "w" else width - 16

        self.displayCanvas.create_text(
            xPos,
            height // 2,
            text=renderedText,
            fill=colorBorderLight,
            font=self.displayFont,
            anchor=anchor,
            tags="content",
        )

    def _update_display_sizes(self, width: int) -> None:
        # Sizes both boxes to fill mainFrame's width while preserving outer (16px) and inner (14px) margins.
        boxW = max(200, width - 60)
        contextH = max(44, self.contextFont.metrics("linespace") + 20)
        displayH = max(64, self.displayFont.metrics("linespace") + 28)
        self.contextBorder.configure(width=boxW, height=contextH)
        self.displayBorder.configure(width=boxW, height=displayH)
        self.contextCanvas.configure(width=max(1, boxW - 4), height=max(1, contextH - 4))
        self.displayCanvas.configure(width=max(1, boxW - 4), height=max(1, displayH - 4))

    def _update_button_sizes(self, width: int, height: int) -> None:
        # Keeps buttons at their fixed square size and constant label font size.
        btnH = buttonSize
        btnW = btnH

        for borderFrame in self.buttonFrames:
            borderFrame.configure(width=btnW, height=btnH)
            borderFrame.grid_propagate(False)
            borderFrame.pack_propagate(False)

        for btnFont in self.buttonFonts:
            btnFont.configure(size=self.baseButtonFontSize)

    def _scroll_display_right(self) -> None:
        # Redraws the display box so the expression or result is rendered cleanly.
        self._render_display_box()

    def _show_help(self) -> None:
        # Draws a light help box with dark border and dark text over the calculator after current events finish.
        if self.helpVisible and self.helpOverlay is not None:
            return

        self.window.update_idletasks()
        winW = max(240, self.window.winfo_width())
        winH = max(240, self.window.winfo_height())
        winX = self.window.winfo_rootx()
        winY = self.window.winfo_rooty()

        boxW = max(200, winW - 60)
        boxH = max(180, winH - 120)
        boxX = winX + (winW - boxW) // 2
        boxY = winY + (winH - boxH) // 2

        overlay = tk.Toplevel(self.window)
        overlay.overrideredirect(True)
        overlay.transient(self.window)
        overlay.geometry(f"{boxW}x{boxH}+{boxX}+{boxY}")
        overlay.configure(bg=colorBorderDark)
        overlay.lift()

        helpTextBox = tk.Text(
            overlay,
            bg=colorBorderLight,
            fg=colorTextDark,
            font=self.helpFont,
            bd=0,
            highlightthickness=0,
            relief="flat",
            padx=16,
            pady=16,
            wrap="word",
        )
        helpTextBox.pack(fill="both", expand=True, padx=2, pady=2)
        helpText = (
            "Mouse and keyboard both supported.\n\n"
            "Created with tkinter and Python.\n"
            "©︎2026 by Taylor Eruysal."
        )
        helpTextBox.insert("1.0", helpText)
        helpTextBox.configure(state="disabled")

        self.helpOverlay = overlay
        self.helpVisible = True

        # Wait until the opening click/key event finishes before enabling click- or key-to-dismiss.
        self.window.after_idle(lambda: self._arm_help_dismiss(helpTextBox))

    def _arm_help_dismiss(self, helpTextBox: tk.Text) -> None:
        # Arms click and key bindings so any subsequent click or key press dismisses the help box.
        if not self.helpVisible or self.helpOverlay is None:
            return

        self.helpOverlay.lift()
        self.helpOverlay.focus_force()
        helpTextBox.focus_set()
        self.helpOverlay.bind("<Button-1>", self._close_help)
        self.helpOverlay.bind("<Key>", self._close_help)
        helpTextBox.bind("<Button-1>", self._close_help)
        helpTextBox.bind("<Key>", self._close_help)

    def _close_help(self, _event=None) -> str:
        # Destroys the help overlay and restores normal calculator interaction.
        if self.helpOverlay is not None:
            self.helpOverlay.destroy()
            self.helpOverlay = None
        self.helpVisible = False
        self.window.focus_force()
        return "break"

    def _insert_answer(self) -> None:
        # Inserts the last evaluated result into the current expression if available.
        if not self.lastAnswer:
            return

        current = self.displayText
        if current.startswith("Error") or self.justEvaluated:
            self.displayText = ""
            current = ""

        self.justEvaluated = False
        self.isRepeatingResult = False

        stripped = current.rstrip()
        if stripped and (stripped[-1].isdigit() or stripped[-1] in {")", "."}):
            self.displayText += f" X {self.lastAnswer}"
        else:
            self.displayText += self.lastAnswer

        self._scroll_display_right()

    def _clear_calculator(self) -> None:
        # Resets the display expression, status flags, and context message back to cleared state.
        self.displayText = ""
        self.justEvaluated = False
        self.isRepeatingResult = False
        self._set_context("Cleared.")
        self._scroll_display_right()

    def _append_text(self, value: str) -> None:
        # Validates and inserts button presses into the text box according to calculator rules.
        current = self.displayText
        isFreshStart = value.isdigit() or value in {".", "(", "√"}

        # Clear old results or error text if starting a fresh number, "(", or "√".
        if (current.startswith("Error") or self.justEvaluated) and isFreshStart:
            self.displayText = ""
            current = ""

        self.justEvaluated = False
        self.isRepeatingResult = False

        if value == "%":
            # Allow "%" immediately after a digit, ".", or ")".
            stripped = current.rstrip()
            if not stripped or stripped[-1] not in "0123456789.)":
                return
            self.displayText += "%"
            self._scroll_display_right()
            return

        if value == "√":
            # Insert implicit multiplication if "√" follows a digit, ".", or ")".
            stripped = current.rstrip()
            if stripped and (stripped[-1].isdigit() or stripped[-1] in {")", "."}):
                self.displayText += " X √"
            else:
                self.displayText += "√"
            self._scroll_display_right()
            return

        if value == "E":
            # Pressing "E" displays "^" in the text box after a valid number, ".", or ")".
            stripped = current.rstrip()
            if not stripped or stripped[-1] not in "0123456789.)":
                return
            self.displayText += "^"
            self._scroll_display_right()
            return

        if value == "(":
            # Insert implicit multiplication when "(" follows a number, ".", or ")".
            stripped = current.rstrip()
            if stripped and (stripped[-1].isdigit() or stripped[-1] in {")", "."}):
                self.displayText += " X ("
            else:
                self.displayText += "("
            self._scroll_display_right()
            return

        if value == ")":
            # Only allow ")" if there is an open "(" to match and not right after an operator/token start.
            openCount = current.count("(")
            closeCount = current.count(")")
            stripped = current.rstrip()
            if (
                openCount > closeCount
                and stripped
                and stripped[-1] not in {"+", "-", "X", "/", "^", "√", "(", " "}
            ):
                self.displayText += ")"
                self._scroll_display_right()
            return

        if value == ".":
            # Ensure only one decimal point appears within the current number token.
            separators = set(" +-X/^√(")
            lastSep = max((current.rfind(ch) for ch in separators), default=-1)
            activeToken = current[lastSep + 1 :]

            if "." in activeToken:
                return

            if activeToken in ("", "-"):
                self.displayText += "0."
                self._scroll_display_right()
                return

            self.displayText += "."
            self._scroll_display_right()
            return

        operators = {"+", "-", "X", "/"}
        if value in operators:
            stripped = current.rstrip()
            if not stripped:
                # Allow a leading "-" at the very start of the expression.
                if value == "-":
                    self.displayText += "-"
                    self._scroll_display_right()
                return

            lastChar = stripped[-1]
            if lastChar in {"+", "-", "X", "/", "^", "√", "("}:
                # Allow a single "-" after an operator, "^", "√", or "(" for negative numbers.
                if value == "-" and lastChar != "-":
                    self.displayText += "-"
                    self._scroll_display_right()
                return

            self.displayText += f" {value} "
            self._scroll_display_right()
            return

        if value.isdigit():
            # Insert implicit multiplication when typing a digit immediately after ")".
            stripped = current.rstrip()
            if stripped and stripped[-1] == ")":
                self.displayText += f" X {value}"
                self._scroll_display_right()
                return

        self.displayText += value
        self._scroll_display_right()

    def _expand_implicit_multiplication(self, expr: str) -> str:
        # Converts implicit multiplication like 2(3+4), (1+2)3, or 2√9 into explicit '*' for Python.
        expr = re.sub(r"(\d|\))\s*\(", r"\1*(", expr)
        expr = re.sub(r"\)\s*(\d)", r")*\1", expr)
        expr = re.sub(r"(\d|\))\s*√", r"\1*√", expr)
        return expr

    def _expand_percentages(self, expr: str) -> str:
        # Converts trailing "%" on numbers or parenthesized expressions into division by 100.
        return re.sub(r"(\d+(?:\.\d+)?|\))%", r"(\1/100)", expr)

    def _expand_square_roots(self, expr: str) -> str:
        # Converts "√(...)" or "√12.34" into Python's "sqrt(...)" call.
        expr = re.sub(r"√\s*\(", "sqrt(", expr)
        expr = re.sub(r"√\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", expr)
        return expr

    def _set_error_state(self, contextMessage: str) -> None:
        # Displays an error message in the context box and resets evaluation flags.
        self._set_context(contextMessage)
        self._set_display("Error")
        self.justEvaluated = False
        self.isRepeatingResult = False

    def _evaluate_expression(self) -> None:
        # Converts display symbols ("X", "^", "√", "%", implicit multiplication) into Python syntax and evaluates.
        rawExpr = self.displayText.strip()
        if not rawExpr:
            return

        pyExpr = rawExpr.replace("X", "*").replace("^", "**")
        pyExpr = self._expand_percentages(pyExpr)
        pyExpr = self._expand_implicit_multiplication(pyExpr)
        pyExpr = self._expand_square_roots(pyExpr)

        # Allow digits, arithmetic symbols, parentheses, spaces, and "sqrt" for safe evaluation.
        cleanedForCheck = pyExpr.replace("sqrt", "")
        allowedChars = set("0123456789+-*/.() ")
        if not set(cleanedForCheck).issubset(allowedChars):
            self._set_error_state("Unusable symbols or characters!")
            return

        safeGlobals = {"__builtins__": None}
        safeLocals = {"sqrt": math.sqrt}

        try:
            result = eval(pyExpr, safeGlobals, safeLocals)
        except ZeroDivisionError:
            self._set_error_state("Can't divide by zero!")
            return
        except ValueError:
            # Catches invalid math inputs such as square root of a negative number.
            self._set_error_state("Can't square a negative number!")
            return
        except Exception:
            self._set_error_state("Incomplete expression / syntax!")
            return

        resultStr = str(result)
        self.lastAnswer = resultStr
        self.isRepeatingResult = self._has_repeating_decimal(resultStr)
        self._set_context(rawExpr)
        self._set_display(resultStr)
        self.justEvaluated = True

    def _set_context(self, text: str) -> None:
        # Updates the context box above the main display, anchored to the left.
        self.contextText = text
        self._render_context_box()

    def _set_display(self, text: str) -> None:
        # Replaces the contents of the text box and updates the display.
        self.displayText = text
        self._scroll_display_right()

    def _enforce_aspect_ratio(self, event: tk.Event) -> None:
        # Keeps the window proportional to its starting aspect ratio when the user drags its edges.
        if event.widget is not self.window or self.resizing:
            return

        newW, newH = event.width, event.height
        oldW, oldH = self.lastSize
        if (newW, newH) == (oldW, oldH):
            return

        if abs(newW - oldW) >= abs(newH - oldH):
            targetW = max(newW, 320)
            targetH = max(round(targetW / self.aspectRatio), 420)
        else:
            targetH = max(newH, 420)
            targetW = max(round(targetH * self.aspectRatio), 320)

        self.lastSize = (targetW, targetH)
        self._update_display_sizes(targetW)
        self._update_button_sizes(targetW, targetH)
        self._render_context_box()
        self._render_display_box()
        if (targetW, targetH) != (newW, newH):
            self.resizing = True
            self.window.geometry(f"{targetW}x{targetH}")
            self.window.after_idle(self._finish_resize)

    def _finish_resize(self) -> None:
        # Resets the resize flag after geometry adjustments settle.
        self.resizing = False


if __name__ == "__main__":
    # Creates the main tkinter window and starts the application loop when run directly.
    window = tk.Tk()
    app = PythonCalculator(window)
    window.mainloop()