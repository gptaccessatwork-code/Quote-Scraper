"use client"

import { useState } from "react"
import { Search, FileSpreadsheet, AlertTriangle, Loader2, X } from "lucide-react"

type SearchState = "empty" | "loading" | "success" | "error"

interface SearchResult {
  systemType: string
  hours: string
  notes: string
  fileName: string
}

// Mock search function - replace with actual Excel search logic
async function searchExcel(systemNumber: string): Promise<SearchResult | null> {
  // Simulate API delay
  await new Promise((resolve) => setTimeout(resolve, 1500))

  // Mock data for demonstration
  const mockData: Record<string, SearchResult> = {
    "SYS-001": {
      systemType: "HVAC Controller",
      hours: "2,450",
      notes:
        "Primary climate control unit for Building A. Requires quarterly maintenance checks. Last inspection passed with minor recommendations for filter replacement.",
      fileName: "systems_inventory_2024.xlsx",
    },
    "SYS-002": {
      systemType: "Security Panel",
      hours: "8,760",
      notes: "24/7 monitoring station. Connected to 48 sensors across floors 1-5. Battery backup verified.",
      fileName: "security_systems.xlsx",
    },
    "SYS-003": {
      systemType: "Power Distribution",
      hours: "4,200",
      notes: "Main electrical distribution panel. Supports critical infrastructure. Redundant systems in place.",
      fileName: "electrical_inventory.xlsx",
    },
  }

  return mockData[systemNumber.toUpperCase()] || null
}

export default function SystemFinder() {
  const [systemNumber, setSystemNumber] = useState("")
  const [searchState, setSearchState] = useState<SearchState>("empty")
  const [result, setResult] = useState<SearchResult | null>(null)
  const [errorMessage, setErrorMessage] = useState("")

  const handleSearch = async () => {
    if (!systemNumber.trim()) return

    setSearchState("loading")
    setResult(null)
    setErrorMessage("")

    try {
      const searchResult = await searchExcel(systemNumber)

      if (searchResult) {
        setResult(searchResult)
        setSearchState("success")
      } else {
        setErrorMessage(`System number "${systemNumber}" not found in any Excel files.`)
        setSearchState("error")
      }
    } catch {
      setErrorMessage("An error occurred while searching. Please try again.")
      setSearchState("error")
    }
  }

  const handleClear = () => {
    setSystemNumber("")
    setSearchState("empty")
    setResult(null)
    setErrorMessage("")
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") {
      handleSearch()
    }
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="relative overflow-hidden bg-gradient-to-r from-card to-secondary px-6 py-8 border-b border-border">
        <div className="absolute inset-0 bg-gradient-to-r from-primary/5 to-accent/5" />
        <div className="relative max-w-3xl mx-auto">
          <div className="flex items-center gap-3 mb-2">
            <Search className="w-8 h-8 text-primary" />
            <h1 className="text-3xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              System Finder
            </h1>
          </div>
          <p className="text-muted-foreground">Search Excel files for system information</p>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 px-6 py-8">
        <div className="max-w-3xl mx-auto space-y-8">
          {/* Search Section */}
          <section className="space-y-3">
            <label htmlFor="system-number" className="block text-sm font-medium text-foreground">
              System Number
            </label>
            <div className="flex gap-3">
              <input
                id="system-number"
                type="text"
                value={systemNumber}
                onChange={(e) => setSystemNumber(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Enter system number (e.g., SYS-001)"
                className="flex-1 px-4 py-3 bg-input border border-border rounded-lg text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent transition-all duration-250"
              />
              <button
                onClick={handleSearch}
                disabled={!systemNumber.trim() || searchState === "loading"}
                className="px-6 py-3 bg-gradient-to-r from-primary to-accent text-primary-foreground font-semibold rounded-lg transition-all duration-250 hover:translate-y-[-2px] hover:shadow-lg hover:shadow-primary/25 active:translate-y-0 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:translate-y-0 disabled:hover:shadow-none"
              >
                Search
              </button>
            </div>
            <p className="text-sm text-[var(--text-tertiary)]">
              Searches Column D in all configured Excel files
            </p>
          </section>

          {/* Results Section */}
          <section className="min-h-[300px]">
            {/* Empty State */}
            {searchState === "empty" && (
              <div className="flex flex-col items-center justify-center py-16 text-center">
                <div className="w-16 h-16 rounded-full bg-secondary flex items-center justify-center mb-4">
                  <FileSpreadsheet className="w-8 h-8 text-muted-foreground" />
                </div>
                <h3 className="text-lg font-medium text-foreground mb-2">Enter a system number</h3>
                <p className="text-muted-foreground max-w-sm">
                  Type a system number above and click Search to find information from your Excel files.
                </p>
              </div>
            )}

            {/* Loading State */}
            {searchState === "loading" && (
              <div className="flex flex-col items-center justify-center py-16 text-center">
                <div className="w-16 h-16 rounded-full bg-secondary flex items-center justify-center mb-4">
                  <Loader2 className="w-8 h-8 text-primary animate-spin-slow" />
                </div>
                <h3 className="text-lg font-medium text-foreground mb-2">Searching files...</h3>
                <p className="text-muted-foreground">Looking for system number in Excel files</p>
              </div>
            )}

            {/* Error State */}
            {searchState === "error" && (
              <div className="flex flex-col items-center justify-center py-16 text-center animate-slide-up">
                <div className="w-16 h-16 rounded-full bg-destructive/10 flex items-center justify-center mb-4">
                  <AlertTriangle className="w-8 h-8 text-destructive" />
                </div>
                <h3 className="text-lg font-medium text-foreground mb-2">Not Found</h3>
                <p className="text-muted-foreground max-w-sm">{errorMessage}</p>
              </div>
            )}

            {/* Success State */}
            {searchState === "success" && result && (
              <div className="animate-slide-up">
                <div className="bg-card border border-border rounded-xl overflow-hidden">
                  {/* Card Header */}
                  <div className="px-6 py-4 border-b border-border flex items-center justify-between">
                    <h2 className="text-lg font-semibold text-foreground">Results</h2>
                    <span className="text-sm text-primary font-medium">{systemNumber.toUpperCase()}</span>
                  </div>

                  {/* Card Content */}
                  <div className="p-6">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
                      {/* System Type */}
                      <div className="space-y-1">
                        <p className="text-sm text-muted-foreground">System Type</p>
                        <p className="text-lg font-medium text-primary">{result.systemType}</p>
                      </div>

                      {/* Hours */}
                      <div className="space-y-1">
                        <p className="text-sm text-muted-foreground">Hours</p>
                        <p className="text-lg font-medium text-primary">{result.hours}</p>
                      </div>

                      {/* File Name */}
                      <div className="space-y-1">
                        <p className="text-sm text-muted-foreground">Found In</p>
                        <p className="text-lg font-medium text-foreground truncate">{result.fileName}</p>
                      </div>
                    </div>

                    {/* Notes */}
                    <div className="space-y-2">
                      <p className="text-sm text-muted-foreground">Notes</p>
                      <div className="bg-secondary rounded-lg p-4 max-h-32 overflow-y-auto">
                        <p className="text-foreground leading-relaxed">{result.notes}</p>
                      </div>
                    </div>
                  </div>

                  {/* Card Footer */}
                  <div className="px-6 py-4 border-t border-border flex justify-end">
                    <button
                      onClick={handleClear}
                      className="flex items-center gap-2 px-4 py-2 text-muted-foreground hover:text-foreground transition-colors duration-250"
                    >
                      <X className="w-4 h-4" />
                      Clear
                    </button>
                  </div>
                </div>
              </div>
            )}
          </section>
        </div>
      </main>

      {/* Footer */}
      <footer className="px-6 py-4 border-t border-border">
        <div className="max-w-3xl mx-auto flex items-center justify-center gap-2 text-sm text-[var(--text-tertiary)]">
          <span>System Finder</span>
          <span>•</span>
          <span>Vercel UI</span>
        </div>
      </footer>
    </div>
  )
}
