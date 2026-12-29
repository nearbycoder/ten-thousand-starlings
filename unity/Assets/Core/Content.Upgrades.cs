using System.Collections.Generic;
namespace Starlings.Core
{
    public static partial class Content
    {
        // STUB: owned by the rules agent. At least 44 entries.
        public static readonly List<UpgradeDef> Upgrades = new List<UpgradeDef>();
        public static UpgradeDef Find(string id) { foreach (var u in Upgrades) if (u.Id == id) return u; return null; }
    }
}
