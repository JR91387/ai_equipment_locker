# A tour of the screens

Every picture on this page comes from a demo home folder (user `alex`) with a few sample tools in it, not from a real
computer. Your locker shows whatever is on yours.

## First open: an empty locker
![Empty locker: Press Refresh to take stock of your AI tools](../assets/wiki/empty.png)

With `--no-scan` the locker opens empty. Without it, the first scan starts on its own.

## Refresh
![Refresh pressed: the bar says Scanning…](../assets/wiki/refresh.png)

**Refresh** takes stock now. The bar says *Scanning…* until it finishes. The page stays usable, and the shelves fill in
when the scan is done. While `serve` runs, it also scans every 6 hours on its own.

## Shelves
![Shelves: one card per tool with counts of skills, agents and MCP servers](../assets/wiki/shelves.png)

One card per tool, with counts of its skills, agents, MCP servers and plugins, how many places it uses and how much
space they take. Known tools show their own icon. The others get a palette gradient with their initials (see
[Brand and colours](Brand-and-Colours.md)). Click a card to open the tool.

## One tool
![Claude Code opened: skills, agents, MCP servers, folders and files](../assets/wiki/tool.png)

Everything one tool has, grouped by kind: skills, agents, commands, MCP servers, plugins, then the folders and files
behind them with their sizes. **Note, tags, picture** labels the tool itself.

## Kind tabs
![The Skills tab: every skill across all tools, grouped by tool, each with its own topic icon](../assets/wiki/kind.png)

The tabs under the title (**Skills**, **Agents**, **MCP servers**, **Plugins** and so on) show one kind across every
tool, grouped by tool, biggest first. Each tile's big icon hints at the item's topic; the small corner badge is its kind.

## Details: note, tags, favourite, picture
![Detail panel for the code-review skill with a note, two tags, a favourite star and a picture](../assets/wiki/detail.png)

Click any card to see what it is and where it lives, and, when the item declares one, a **Source** link to where it
comes from. Add a note (every earlier version is kept), tags, a favourite star
or a picture of up to 2 MB. Labels live only in the catalogue; your tool files are never touched. Press **Esc** or
**Close** to go back.

## Search
![Search for review: a matching skill and agent](../assets/wiki/search.png)

Type in the box at the top. Case, dashes, dots and underscores do not matter, so `code review`, `Code-Review` and
`code_review` all find the same skill. Clear the box to go back to the shelves.

## Table
![Everything table sorted by kind, with tool, name, path and size](../assets/wiki/table.png)

**Table** lists everything in one place. Click a column heading to sort by it; click again to reverse.

## Pin a folder
![Pin box under the shelves: Pinned. It shows after the next scan.](../assets/wiki/pin-folder.png)

The box under the shelves adds any folder the built-in list does not know about. It is included in every scan from
then on.

## On a phone
<img src="../assets/wiki/phone.png" alt="Shelves on a phone: the search box moves under the title" width="320">

The page fits small screens: the search box moves under the title and the cards stack. To reach the locker from
another device, see [View from another machine](View-From-Another-Machine.md).

## Ask from an LLM
The same catalogue answers questions over MCP: *"Which MCP servers are configured on this machine?"* See
[Use with an LLM](Use-with-an-LLM.md).
