# Pagination provenance and terms

Original plugin: **Pico Pagination Plugin**, version **1.7**, by **Andrew Meyer**
([rewdy.com](http://rewdy.com)). This adaptation starts from
[`rewdy/Pico-Pagination@1d15849f4946c62490f25c3b33a3069ddc0d5649`](https://github.com/rewdy/Pico-Pagination/tree/1d15849f4946c62490f25c3b33a3069ddc0d5649),
[`10-Pagination.php`](https://github.com/rewdy/Pico-Pagination/blob/1d15849f4946c62490f25c3b33a3069ddc0d5649/10-Pagination.php),
Git blob `94b81947871da698068c6f733981da3913c2480f`, original file SHA-256
`bb7eec6b901e186df67f0110fe797ec68d6b2e7f329cb1a885715bd40b7a58b0`.

The original header explicitly declares `@author Andrew Meyer`,
`@license http://opensource.org/licenses/MIT` and `@version 1.7`.
That header is preserved in the adapted PHP source. The pinned upstream tree
contains no standalone LICENSE or COPYING file and states no copyright year;
this notice does not invent one or attribute Pico Tags' separate notice to it.

This port replaces the global early slice and `/page/N` routing with an
explicit, ordered `paginate` operation and Pico's canonical URL builder. It
adds API 4 / Twig 3 integration and guarded optional-template support. Its
changes are recorded in this repository's version history under the repository
[MIT license](../../LICENSE.md).

## Terms referred to by upstream's MIT declaration

The following standard MIT permission and disclaimer are supplied here for
recipients, from the [Open Source Initiative's MIT text](https://opensource.org/license/mit).
They are added here, not copied from an upstream LICENSE file. The original
author attribution is Andrew Meyer, as preserved above and in the PHP header.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
