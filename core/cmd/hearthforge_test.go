package cmd

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	sharedconfig "github.com/gartner24/forge/shared/config"
)

// setupHF points HOME at a temp dir with an initialized forge config and
// resets the hearthforge flag globals to their defaults, in JSON mode.
func setupHF(t *testing.T) string {
	t.Helper()
	tmp := t.TempDir()
	t.Setenv("HOME", tmp)
	installDir := filepath.Join(tmp, "infra")
	cfg := sharedconfig.Config{Forge: sharedconfig.ForgeConfig{
		Domain:     "test.example.com",
		DataDir:    filepath.Join(tmp, "data"),
		InstallDir: installDir,
	}}
	cfgPath := filepath.Join(tmp, ".forge", "config.toml")
	if err := os.MkdirAll(filepath.Dir(cfgPath), 0755); err != nil {
		t.Fatal(err)
	}
	if err := writeConfig(&cfg, cfgPath); err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Join(installDir, "registry"), 0755); err != nil {
		t.Fatal(err)
	}

	outputFormat = "json"
	hfApID, hfApRepo, hfApBranch, hfApStack, hfApPort = "", "", "main", "node", 0
	hfApDomain, hfApCPUs, hfApMemory = "", "1.0", "512m"
	hfAdDev, hfAdPubkey, hfAdProject, hfAdIDE, hfAdRecreate = "", "", "", "vscode", false
	t.Cleanup(func() { outputFormat = "" })
	return installDir
}

func wantErrContains(t *testing.T, err error, substr string) {
	t.Helper()
	if err == nil {
		t.Fatalf("expected error containing %q, got nil", substr)
	}
	if !strings.Contains(err.Error(), substr) {
		t.Fatalf("error %q does not contain %q", err, substr)
	}
}

func TestHFAddProjectValidation(t *testing.T) {
	cases := []struct {
		name string
		set  func()
		want string
	}{
		{"missing id", func() { hfApRepo = "https://x/r.git" }, "--id is required"},
		{"missing repo", func() { hfApID = "app" }, "--repo is required"},
		{"bad slug", func() { hfApID = "App;rm"; hfApRepo = "https://x/r.git" }, "not a valid slug"},
		{"bad stack", func() { hfApID = "app"; hfApRepo = "https://x/r.git"; hfApStack = "ruby" }, "--stack must be"},
		{"port too high", func() { hfApID = "app"; hfApRepo = "https://x/r.git"; hfApPort = 70000 }, "--port must be"},
		{"negative port", func() { hfApID = "app"; hfApRepo = "https://x/r.git"; hfApPort = -1 }, "--port must be"},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			installDir := setupHF(t)
			c.set()
			wantErrContains(t, runHFAddProject(nil, nil), c.want)
			if _, err := os.Stat(filepath.Join(installDir, "registry", "projects.json")); !os.IsNotExist(err) {
				t.Fatal("projects.json written despite invalid input")
			}
		})
	}
}

func TestHFAddProjectWritesRegistry(t *testing.T) {
	installDir := setupHF(t)
	hfApID, hfApRepo, hfApStack, hfApPort = "app", "https://x/r.git", "python", 3000
	if err := runHFAddProject(nil, nil); err != nil {
		t.Fatalf("add-project: %v", err)
	}
	pf, err := readProjectsFile(filepath.Join(installDir, "registry", "projects.json"))
	if err != nil {
		t.Fatal(err)
	}
	if len(pf.Projects) != 1 || pf.Projects[0].ID != "app" || pf.Projects[0].Stack != "python" || !pf.Projects[0].Preview.Enabled {
		t.Fatalf("unexpected projects: %+v", pf.Projects)
	}
}

func TestHFAddDevValidation(t *testing.T) {
	const key = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIExample dev@host"
	cases := []struct {
		name string
		set  func()
		want string
	}{
		{"missing dev", func() { hfAdProject, hfAdPubkey = "app", key }, "--dev is required"},
		{"missing project", func() { hfAdDev, hfAdPubkey = "alice", key }, "--project is required"},
		{"missing pubkey", func() { hfAdDev, hfAdProject = "alice", "app" }, "--pubkey is required"},
		{"bad dev slug", func() { hfAdDev, hfAdProject, hfAdPubkey = "Alice!", "app", key }, "invalid --dev"},
		{"bad project slug", func() { hfAdDev, hfAdProject, hfAdPubkey = "alice", "../app", key }, "invalid --project"},
		{"bad key", func() { hfAdDev, hfAdProject, hfAdPubkey = "alice", "app", "not-a-key" }, "invalid public key"},
		{"unknown project", func() { hfAdDev, hfAdProject, hfAdPubkey = "alice", "app", key }, "not found"},
	}
	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			setupHF(t)
			c.set()
			wantErrContains(t, runHFAddDev(nil, nil), c.want)
		})
	}
}
