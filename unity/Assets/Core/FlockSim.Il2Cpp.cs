using System;
// IL2CPP looks for this attribute by name: it drops the array and null checks from the flock's inner loops in web and Android builds.
namespace Unity.IL2CPP.CompilerServices
{
    internal enum Option { NullChecks = 1, ArrayBoundsChecks = 2, DivideByZeroChecks = 3 }
    [AttributeUsage(AttributeTargets.Assembly | AttributeTargets.Struct | AttributeTargets.Class | AttributeTargets.Method | AttributeTargets.Property, Inherited = false, AllowMultiple = true)]
    internal sealed class Il2CppSetOptionAttribute : Attribute { public Option Option { get; } public object Value { get; } public Il2CppSetOptionAttribute(Option option, object value) { Option = option; Value = value; } }
}
