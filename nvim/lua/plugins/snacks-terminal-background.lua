return {
  {
    "snacks.nvim",
    init = function()
      local function set_terminal_background()
        vim.api.nvim_set_hl(0, "SnacksTerminalTransparent", { bg = "NONE", ctermbg = "NONE" })
      end

      vim.api.nvim_create_autocmd("ColorScheme", {
        group = vim.api.nvim_create_augroup("SnacksTerminalBackground", { clear = true }),
        callback = set_terminal_background,
      })
      set_terminal_background()
    end,
    opts = {
      terminal = {
        win = {
          wo = {
            winhighlight = "Normal:SnacksTerminalTransparent,NormalNC:SnacksTerminalTransparent",
          },
        },
      },
    },
  },
}
