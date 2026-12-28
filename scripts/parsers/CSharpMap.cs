using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using Microsoft.CodeAnalysis.CSharp.Syntax;

public static class CSharpMap
{
    static string Signature(BaseParameterListSyntax list)
    {
        return "(" + string.Join(", ", list.Parameters.Select(p =>
            string.Join(" ", p.Modifiers.Select(m => m.Text).Append(p.Type?.WithoutTrivia().ToString())))) + ")";
    }

    static string Name(SyntaxNode node)
    {
        return node switch
        {
            BaseNamespaceDeclarationSyntax ns => ns.Name.ToString(),
            TypeDeclarationSyntax t => t.Identifier.Text + t.TypeParameterList,
            BaseTypeDeclarationSyntax t => t.Identifier.Text,
            DelegateDeclarationSyntax d => d.Identifier.Text + d.TypeParameterList + Signature(d.ParameterList),
            MethodDeclarationSyntax m => m.ExplicitInterfaceSpecifier?.ToString() + m.Identifier.Text + m.TypeParameterList + Signature(m.ParameterList),
            ConstructorDeclarationSyntax c => c.Identifier.Text + Signature(c.ParameterList),
            DestructorDeclarationSyntax d => "~" + d.Identifier.Text + "()",
            LocalFunctionStatementSyntax f => f.Identifier.Text + f.TypeParameterList + Signature(f.ParameterList),
            OperatorDeclarationSyntax op => "operator " + op.OperatorToken.Text + Signature(op.ParameterList),
            ConversionOperatorDeclarationSyntax op => op.ImplicitOrExplicitKeyword.Text + " operator " + op.Type + Signature(op.ParameterList),
            _ => null
        };
    }

    static string Kind(SyntaxNode node)
    {
        return node switch
        {
            RecordDeclarationSyntax => "record",
            StructDeclarationSyntax => "struct",
            InterfaceDeclarationSyntax => "interface",
            EnumDeclarationSyntax => "enum",
            ClassDeclarationSyntax => "class",
            DelegateDeclarationSyntax => "delegate",
            ConstructorDeclarationSyntax => "constructor",
            BaseMethodDeclarationSyntax => "method",
            LocalFunctionStatementSyntax => "function",
            _ => null
        };
    }

    public static void Main()
    {
        var files = JsonSerializer.Deserialize<Dictionary<string, string>>(Console.In.ReadToEnd());
        var results = new Dictionary<string, List<object[]>>();
        foreach (var file in files)
        {
            var tree = CSharpSyntaxTree.ParseText(file.Value, new CSharpParseOptions(LanguageVersion.Preview));
            if (tree.GetDiagnostics().Any(d => d.Severity == DiagnosticSeverity.Error))
            {
                results[file.Key] = null;
                continue;
            }
            var rows = results[file.Key] = new List<object[]>();
            foreach (var node in tree.GetRoot().DescendantNodes())
            {
                var kind = Kind(node);
                if (kind == null) continue;
                var line = node.GetLocation().GetLineSpan().StartLinePosition.Line + 1;
                var name = string.Join(".", node.AncestorsAndSelf().Reverse().Select(Name).Where(n => n != null));
                rows.Add(new object[] {line, kind, name});
                if (node is TypeDeclarationSyntax t && t.ParameterList != null)
                    rows.Add(new object[] {line, "constructor", name + "." + t.Identifier.Text + Signature(t.ParameterList)});
            }
        }
        Console.Write(JsonSerializer.Serialize(results));
    }
}
