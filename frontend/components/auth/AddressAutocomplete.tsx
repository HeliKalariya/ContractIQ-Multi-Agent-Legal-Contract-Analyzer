"use client";

import { LoaderCircle, MapPin } from "lucide-react";
import { useEffect, useState } from "react";

import { API_URL } from "@/lib/api";

export type AddressSuggestion = {
  place_id: string;
  formatted: string;
  city?: string | null;
  state?: string | null;
  country?: string | null;
  postcode?: string | null;
};

type AddressAutocompleteProps = {
  value: string;
  placeId: string;
  onSelect: (suggestion: AddressSuggestion | null) => void;
  disabled?: boolean;
  label?: string;
  helpText?: string;
  error?: string;
};

/** A selection-only address field backed by the server's Geoapify proxy. */
export default function AddressAutocomplete({
  value,
  placeId,
  onSelect,
  disabled = false,
  label = "Address",
  helpText = "",
  error,
}: AddressAutocompleteProps) {
  const [query, setQuery] = useState(value);
  const [suggestions, setSuggestions] = useState<AddressSuggestion[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [searchError, setSearchError] = useState("");
  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    // Keep the input in sync with a confirmed selection. When a user begins
    // replacing a saved address we clear the parent selection, but keep their
    // typed search text visible.
    if (!placeId && !value) return;
    const timeoutId = window.setTimeout(() => setQuery(value), 0);
    return () => window.clearTimeout(timeoutId);
  }, [placeId, value]);

  useEffect(() => {
    const searchText = query.trim();
    if (disabled || placeId || searchText.length < 3) {
      const timeoutId = window.setTimeout(() => {
        setSuggestions([]);
        setSearchError("");
        setIsLoading(false);
      }, 0);
      return () => window.clearTimeout(timeoutId);
    }

    const controller = new AbortController();
    const timeoutId = window.setTimeout(async () => {
      setIsLoading(true);
      setSearchError("");
      try {
        const response = await fetch(
          `${API_URL}/api/auth/address-suggestions?text=${encodeURIComponent(searchText)}`,
          { signal: controller.signal },
        );
        const payload = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(payload.detail ?? "Could not load address suggestions.");
        setSuggestions(payload.suggestions ?? []);
        setIsOpen(true);
      } catch (requestError) {
        if (requestError instanceof DOMException && requestError.name === "AbortError") return;
        setSuggestions([]);
        setSearchError(requestError instanceof Error ? requestError.message : "Could not load address suggestions.");
      } finally {
        setIsLoading(false);
      }
    }, 350);

    return () => {
      controller.abort();
      window.clearTimeout(timeoutId);
    };
  }, [disabled, placeId, query]);

  function changeQuery(nextQuery: string) {
    setQuery(nextQuery);
    setIsOpen(true);
    if (placeId || value) onSelect(null);
  }

  return (
    <div className="relative mt-4">
      <label className="mb-2 block text-sm font-semibold text-[#181211]" htmlFor="address-search">{label}</label>
      <div className="relative">
        <MapPin className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-[#67758A]" size={17} />
        <input
          id="address-search"
          type="text"
          value={query}
          disabled={disabled}
          autoComplete="off"
          onFocus={() => !placeId && setIsOpen(true)}
          onChange={(event) => changeQuery(event.target.value)}
          placeholder="Enter your address"
          className="h-11 min-w-0 w-full rounded-xl border border-black/15 bg-[#F1EDE3] py-0 pl-10 pr-10 text-sm text-[#181211] placeholder:text-[#67758A] outline-none transition focus:border-[#181211] focus:ring-2 focus:ring-black/10 disabled:cursor-default disabled:opacity-75"
        />
        {isLoading && <LoaderCircle className="absolute right-3 top-1/2 -translate-y-1/2 animate-spin text-[#67758A]" size={17} />}
      </div>
      {helpText && <p className="mt-1.5 text-xs text-[#67758A]">{helpText}</p>}
      {error && <p className="mt-1.5 text-xs font-medium text-red-600">{error}</p>}
      {searchError && <p className="mt-1.5 text-xs font-medium text-red-600">{searchError}</p>}
      {isOpen && !disabled && !placeId && (suggestions.length > 0 || query.trim().length >= 3) && (
        <div className="absolute z-30 mt-2 max-h-60 w-full overflow-y-auto rounded-xl border border-black/15 bg-[#F7F3EA] p-1 shadow-xl">
          {suggestions.map((suggestion) => (
            <button
              key={suggestion.place_id}
              type="button"
              className="flex w-full items-start gap-2 rounded-lg px-3 py-2.5 text-left text-sm text-[#181211] transition hover:bg-black/5"
              onMouseDown={(event) => event.preventDefault()}
              onClick={() => {
                onSelect(suggestion);
                setQuery(suggestion.formatted);
                setSuggestions([]);
                setIsOpen(false);
              }}
            >
              <MapPin className="mt-0.5 shrink-0 text-[#526174]" size={16} />
              <span>{suggestion.formatted}</span>
            </button>
          ))}
          {!isLoading && !searchError && suggestions.length === 0 && <p className="px-3 py-2.5 text-sm text-[#67758A]">No matching address found. Try a more specific search.</p>}
        </div>
      )}
    </div>
  );
}
