package cmd

import "github.com/spf13/cobra"

var sparkforgeCmd = &cobra.Command{
	Use:                "sparkforge",
	Short:              "Notifications (SparkForge)",
	Long:               "Delegates to the sparkforge binary. Install SparkForge with: forge install sparkforge && forge start sparkforge",
	DisableFlagParsing: true,
	RunE:               delegateTo("sparkforge"),
}

func init() {
	rootCmd.AddCommand(sparkforgeCmd)
}
