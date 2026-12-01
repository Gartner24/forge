package cmd

import (
	"os"
	"path/filepath"
	"testing"
)

func TestSparkforgeCommandDelegates(t *testing.T) {
	c, _, err := rootCmd.Find([]string{"sparkforge"})
	if err != nil || c.Name() != "sparkforge" {
		t.Fatalf("forge sparkforge not registered: %v", err)
	}
	if !c.DisableFlagParsing {
		t.Fatal("forge sparkforge must pass flags through to the binary")
	}
}

func TestResolveModuleBinFallsBackToPath(t *testing.T) {
	tmp := t.TempDir()
	t.Setenv("HOME", tmp) // no forge config, so resolution goes to PATH
	bin := filepath.Join(tmp, "sparkforge")
	if err := os.WriteFile(bin, []byte("#!/bin/sh\n"), 0755); err != nil {
		t.Fatal(err)
	}
	t.Setenv("PATH", tmp)

	got, err := resolveModuleBin("sparkforge")
	if err != nil || got != bin {
		t.Fatalf("resolveModuleBin = %q, %v; want %q", got, err, bin)
	}

	t.Setenv("PATH", t.TempDir())
	if _, err := resolveModuleBin("sparkforge"); err == nil {
		t.Fatal("want error when sparkforge is not installed")
	}
}
