# Copyright (C) 2018 Google Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


"""Regression tests for docstrings used by the CLI help renderer."""

import unittest

from fire import docstrings


class DocstringsRegressionTest(unittest.TestCase):

  def test_summary_without_colon(self):
    self.assertEqual(docstrings.parse('Returns').summary, 'Returns')

  def test_title_prefix_is_not_a_section(self):
    self.assertEqual(docstrings.parse('ReturnX: example').summary,
                     'ReturnX: example')

  def test_generic_type_brackets(self):
    arg = docstrings.parse('Args:\n  x (list[int]): docs').args[0]
    self.assertEqual(arg.type, 'list[int]')

  def test_indented_example_colon(self):
    arg = docstrings.parse('Args:\n  x: docs\n    Example: a:b').args[0]
    self.assertEqual(arg.description, 'docs Example: a:b')

  def test_unrecognized_colon_continuation(self):
    arg = docstrings.parse('Args:\n  x: docs\n  - ex: a:b').args[0]
    self.assertEqual(arg.description, 'docs - ex: a:b')

  def test_unicode_parameter(self):
    self.assertEqual(docstrings.parse('Args:\n  café: ok\n  α: ok').args[1].name, 'α')

  def test_google_variadic_argument(self):
    self.assertEqual(docstrings.parse('Args:\n  *items: values').args[0].name, 'items')

  def test_rst_multiword_type(self):
    arg = docstrings.parse(':param dict[str, int] mapping: docs').args[0]
    self.assertEqual(arg.type, 'dict[str, int]')

  def test_rst_key_after_type(self):
    arg = docstrings.parse(':type level: int\n:key level: docs').args[0]
    self.assertIsInstance(arg, docstrings.KwargInfo)

  def test_rst_exception_name(self):
    self.assertEqual(docstrings.parse(':raises ValueError: bad').raises,
                     'ValueError: bad')

  def test_rst_malformed_directive(self):
    self.assertEqual(docstrings.parse(':param missing').summary, ':param missing')

  def test_rst_no_name(self):
    self.assertIsNone(docstrings.parse(':param: missing name').args)

  def test_numpy_group_description(self):
    args = docstrings.parse('Parameters\n----------\nx, y : float\n    Two axes.').args
    self.assertEqual([arg.description for arg in args], ['Two axes.', 'Two axes.'])

  def test_numpy_one_word_description(self):
    args = docstrings.parse('Parameters\n----------\nx : float\n    Degrees').args
    self.assertEqual(len(args), 1)
    self.assertEqual(args[0].description, 'Degrees')

  def test_numpy_later_colon_in_description(self):
    args = docstrings.parse('Parameters\n----------\nx : float\n    A value.\n    Example: 4').args
    self.assertEqual(args[0].description, 'A value. Example: 4')

  def test_numpy_tabs_between_names(self):
    args = docstrings.parse('Parameters\n----------\nx\ty : int\n    Count.').args
    self.assertEqual([arg.name for arg in args], ['x', 'y'])

  def test_rst_paragraph_breaks(self):
    arg = docstrings.parse(':param x: first\n\n\n  second').args[0]
    self.assertEqual(arg.description, 'first\n\nsecond')

  def test_google_section_does_not_reuse_previous_argument(self):
    arg = docstrings.parse('Args:\n  x: docs\nReturns: ok\nArgs:\n  orphan').args[0]
    self.assertEqual(arg.description, 'docs')
