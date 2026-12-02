return {
  {
    "snacks.nvim",
    init = function()
      local function set_explorer_background()
        vim.api.nvim_set_hl(0, "SnacksExplorerTransparent", { bg = "NONE", ctermbg = "NONE" })
      end

      vim.api.nvim_create_autocmd("ColorScheme", {
        group = vim.api.nvim_create_augroup("SnacksExplorerBackground", { clear = true }),
        callback = set_explorer_background,
      })
      set_explorer_background()
    end,
    opts = {
      picker = {
        sources = {
          explorer = {
            on_show = function(picker)
              local list = picker.list.win
              local options = picker.layout.win_opts.list.wo
              options.winhighlight = Snacks.util.winhl(options.winhighlight, {
                Normal = "SnacksExplorerTransparent",
                NormalNC = "SnacksExplorerTransparent",
                NormalFloat = "SnacksExplorerTransparent",
              })
              Snacks.util.wo(list.win, { winhighlight = options.winhighlight })
            end,
          },
        },
      },
    },
  },
}
