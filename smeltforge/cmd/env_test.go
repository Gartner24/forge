package cmd

import "testing"

func TestEnvSetGetListUnset(t *testing.T) {
	t.Setenv("HOME", t.TempDir())
	outputFormat = "json"
	t.Cleanup(func() { outputFormat = "" })

	if err := runEnvSet(nil, []string{"app", "DB_URL", "postgres://x"}); err != nil {
		t.Fatalf("set: %v", err)
	}
	if err := runEnvSet(nil, []string{"other", "DB_URL", "y"}); err != nil {
		t.Fatalf("set other: %v", err)
	}

	store, err := loadSecrets()
	if err != nil {
		t.Fatal(err)
	}
	val, err := store.Get("smeltforge.app.DB_URL")
	if err != nil || val != "postgres://x" {
		t.Fatalf("stored value = %q, %v", val, err)
	}
	if err := runEnvGet(nil, []string{"app", "DB_URL"}); err != nil {
		t.Fatalf("get: %v", err)
	}
	if err := runEnvList(nil, []string{"app"}); err != nil {
		t.Fatalf("list: %v", err)
	}

	if err := runEnvUnset(nil, []string{"app", "DB_URL"}); err != nil {
		t.Fatalf("unset: %v", err)
	}
	store, err = loadSecrets()
	if err != nil {
		t.Fatal(err)
	}
	if _, err := store.Get("smeltforge.app.DB_URL"); err == nil {
		t.Fatal("key still present after unset")
	}
	if val, err := store.Get("smeltforge.other.DB_URL"); err != nil || val != "y" {
		t.Fatalf("unset touched another project: %q, %v", val, err)
	}
	if err := runEnvGet(nil, []string{"app", "DB_URL"}); err == nil {
		t.Fatal("get after unset should fail")
	}
}
