"""Error classes used by simplejson
"""
__all__ = ['JSONDecodeError']


def linecol(doc, pos):
    """Compute line number and column offset for a position in a document.

    Returns (lineno, colno) where lineno is 1-based and colno is the
    0-based offset from the start of the line. This makes colno
    consistent with pos (both are 0-based offsets suitable for slicing).
    """
    lineno = doc.count('\n', 0, pos) + 1
    if lineno == 1:
        colno = pos
    else:
        colno = pos - doc.rindex('\n', 0, pos) - 1
    return lineno, colno


def _format_char_position(pos):
    """Format a character position for display.

    Uses 1-based indexing for consistency with line and column numbers,
    which are also 1-based in error messages.
    """
    return pos + 1


def _extract_error_line(doc, pos):
    """Extract the line of text containing the given position.

    Returns a tuple of (line_text, offset_in_line) where offset_in_line
    is the 0-based offset of pos within the returned line_text.
    """
    if not doc:
        return '', 0
    # Clamp pos to valid range
    pos = max(0, min(pos, len(doc)))
    line_start = doc.rfind('\n', 0, pos) + 1
    line_end = doc.find('\n', pos)
    if line_end == -1:
        line_end = len(doc)
    return doc[line_start:line_end], pos - line_start


def errmsg(msg, doc, pos, end=None):
    lineno, colno = linecol(doc, pos)
    msg = msg.replace('%r', repr(doc[pos:pos + 1]))
    # Display columns as 1-based for human readability
    display_col = colno + 1
    if end is None:
        fmt = '%s: line %d column %d (char %d)'
        return fmt % (msg, lineno, display_col, _format_char_position(pos))
    endlineno, endcolno = linecol(doc, end)
    end_display_col = endcolno + 1
    fmt = '%s: line %d column %d - line %d column %d (char %d - %d)'
    return fmt % (msg, lineno, display_col, endlineno, end_display_col,
                  _format_char_position(pos), _format_char_position(end))


class JSONDecodeError(ValueError):
    """Subclass of ValueError with the following additional properties:

    msg: The unformatted error message
    doc: The JSON document being parsed
    pos: The start index of doc where parsing failed (0-based)
    end: The end index of doc where parsing failed (may be None)
    lineno: The line corresponding to pos (1-based)
    colno: The column offset corresponding to pos (0-based)
    endlineno: The line corresponding to end (may be None, 1-based)
    endcolno: The column offset corresponding to end (may be None, 0-based)

    """
    # Note that this exception is used from _speedups
    def __init__(self, msg, doc, pos, end=None):
        ValueError.__init__(self, errmsg(msg, doc, pos, end=end))
        self.msg = msg
        self.doc = doc
        self.pos = pos
        self.end = end
        self.lineno, self.colno = linecol(doc, pos)
        if end is not None:
            self.endlineno, self.endcolno = linecol(doc, end)
        else:
            self.endlineno, self.endcolno = None, None

    def highlight(self, context_chars=40):
        """Return a string showing the error location in the document.

        Displays the relevant line with a caret (^) pointing at the
        error position, useful for diagnostic output.
        """
        line_text, offset = _extract_error_line(self.doc, self.pos)
        if not line_text:
            return ''
        # Truncate long lines around the error position
        if len(line_text) > context_chars:
            half = context_chars // 2
            start = max(0, offset - half)
            end = min(len(line_text), offset + half)
            line_text = line_text[start:end]
            offset = offset - start
        pointer = ' ' * offset + '^'
        return '%s\n%s' % (line_text, pointer)

    def to_dict(self):
        """Return a dictionary representation of the error details.

        Useful for serializing error information in APIs or logging.
        """
        result = {
            'msg': self.msg,
            'pos': self.pos,
            'lineno': self.lineno,
            'colno': self.colno,
        }
        if self.end is not None:
            result['end'] = self.end
            result['endlineno'] = self.endlineno
            result['endcolno'] = self.endcolno
        return result

    def __reduce__(self):
        return self.__class__, (self.msg, self.doc, self.pos, self.end)
